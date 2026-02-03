import asyncio
import json
import logging
import os
from datetime import datetime
from contextlib import asynccontextmanager
import asyncpg
import websockets
import httpx
from fastapi import FastAPI, HTTPException
import uvicorn
from dotenv import load_dotenv

load_dotenv()

# Improved logging format
logging.basicConfig(
    level=logging.INFO, 
    format='%(asctime)s | %(levelname)s | %(message)s',
    datefmt='%H:%M:%S'
)
logger = logging.getLogger("CryptoMonitor")

# Configuration
DB_URL = os.getenv("MONITOR_DATABASE_URL")
TRON_SOCKET_URL = os.getenv("TRON_SOCKET_URL", "wss://apilist.tronscan.org/api/tronsocket/homepage")
ETHERSCAN_API_KEY = os.getenv("ETHERSCAN_API_KEY")

# Wallets (Comma separated in .env)
TRON_WALLETS = [w.strip() for w in os.getenv("TRON_WALLET_ADDRESSES", "").split(",") if w.strip()]
ETH_WALLETS = [w.strip().lower() for w in os.getenv("ETH_WALLET_ADDRESSES", "").split(",") if w.strip()]

USDT_CONTRACT_ETH = "0xdAC17F958D2ee523a2206206994597C13D831ec7"
http_client = httpx.AsyncClient(timeout=10)

async def init_db():
    if not DB_URL:
        logger.error("❌ MONITOR_DATABASE_URL is missing!")
        return
    conn = await asyncpg.connect(DB_URL)
    try:
        await conn.execute('''
            CREATE TABLE IF NOT EXISTS crypto_transactions (
                id SERIAL PRIMARY KEY,
                network VARCHAR(10) NOT NULL, -- 'TRON' or 'ETH'
                tx_hash VARCHAR(100) UNIQUE NOT NULL,
                from_address VARCHAR(100),
                to_address VARCHAR(100) NOT NULL,
                amount DECIMAL NOT NULL,
                timestamp TIMESTAMP NOT NULL,
                raw_data JSONB
            );
            CREATE INDEX IF NOT EXISTS idx_tx_hash ON crypto_transactions(tx_hash);
            CREATE INDEX IF NOT EXISTS idx_network ON crypto_transactions(network);
            CREATE INDEX IF NOT EXISTS idx_to_address ON crypto_transactions(to_address);
        ''')
        logger.info("📡 Database Initialized Successfully (TRON/ETH).")
    finally:
        await conn.close()

async def save_transaction(network, data):
    try:
        conn = await asyncpg.connect(DB_URL)
        await conn.execute('''
            INSERT INTO crypto_transactions (network, tx_hash, from_address, to_address, amount, timestamp, raw_data)
            VALUES ($1, $2, $3, $4, $5, $6, $7)
            ON CONFLICT (tx_hash) DO NOTHING
        ''', network, data['hash'], data['from'], data['to'], data['amount'], data['timestamp'], json.dumps(data, default=str))
        await conn.close()
        logger.info(f"💰 [{network}] TRANSACTION SAVED!")
        logger.info(f"   💵 Amount: {data['amount']} USDT")
        logger.info(f"   🎯 To Wallet: {data['to']}")
        logger.info(f"   🔗 Hash: {data['hash']}")
    except Exception as e:
        logger.error(f"❌ DB Error: {e}")

# ==============================================================================
# TRON MONITORING LOGIC
# ==============================================================================
async def get_tron_details(tx_hash):
    url = f"https://apilist.tronscan.org/api/transaction-info?hash={tx_hash}"
    try:
        response = await http_client.get(url)
        if response.status_code == 200:
            data = response.json()
            transfers = data.get('trc20TransferInfo', [])
            for t in transfers:
                if t.get('symbol') == 'USDT':
                    return {
                        'from': t.get('from_address'),
                        'to': t.get('to_address'),
                        'amount': float(t.get('amount_str', 0)) / (10 ** t.get('decimals', 6)),
                        'hash': tx_hash,
                        'timestamp': datetime.fromtimestamp(data.get('timestamp', 0) / 1000)
                    }
    except: pass
    return None

async def tron_monitor_task():
    while True:
        try:
            async with websockets.connect(TRON_SOCKET_URL, ping_interval=20) as ws:
                logger.info("🔴 TRON mointoring active...")
                async for message in ws:
                    data = json.loads(message)
                    if 'latest_transaction_info' in data:
                        for tx in data['latest_transaction_info'].get('data', []):
                            if tx.get('tag') == 'USDT Token':
                                tx_hash = tx.get('hash')
                                details = await get_tron_details(tx_hash)
                                if details:
                                    if details['to'] in TRON_WALLETS:
                                        logger.info(f"✨ [TRON] Match Found! Wallet: {details['to']}")
                                        await save_transaction('TRON', details)
                                    else:
                                        # Optional: log other background activity to show it's working
                                        # logger.info(f"☁️ [TRON] External USDT move: {details['amount']} to {details['to'][:10]}...")
                                        pass
        except Exception as e:
            logger.error(f"⚠️ Tron socket drop: {e}. Retrying...")
            await asyncio.sleep(5)

# ==============================================================================
# ETHEREUM MONITORING LOGIC
# ==============================================================================
async def eth_monitor_task():
    if not ETHERSCAN_API_KEY:
        logger.warning("❌ ETHERSCAN_API_KEY missing. Ethereum disabled.")
        return
    logger.info("🔵 ETHEREUM monitoring active...")
    while True:
        for wallet in ETH_WALLETS:
            try:
                # Etherscan API V2 Migration: URL changed to v2/api and added chainid=1
                url = f"https://api.etherscan.io/v2/api?chainid=1&module=account&action=tokentx&contractaddress={USDT_CONTRACT_ETH}&address={wallet}&page=1&offset=5&sort=desc&apikey={ETHERSCAN_API_KEY}"
                response = await http_client.get(url)
                if response.status_code == 200:
                    data = response.json()
                    if data.get('status') == '1':
                        for tx in data.get('result', []):
                            if tx.get('to').lower() == wallet.lower():
                                logger.info(f"✨ [ETH] Match Found! Wallet: {wallet}")
                                await save_transaction('ETH', {
                                    'hash': tx.get('hash'),
                                    'from': tx.get('from'),
                                    'to': wallet,
                                    'amount': float(tx.get('value')) / (10 ** int(tx.get('tokenDecimal', 6))),
                                    'timestamp': datetime.fromtimestamp(int(tx.get('timeStamp'))),
                                    'data': tx
                                })
                    elif data.get('message') == 'NOTOK':
                        logger.error(f"⚠️ Etherscan API Error: {data.get('result')}")
            except Exception as e:
                logger.error(f"❌ ETH Error ({wallet}): {e}")
            await asyncio.sleep(2) # Rate limit respect
        
        # logger.info("💤 ETH Poll cycle finished. Resting...")
        await asyncio.sleep(25)

# ==============================================================================
# FASTAPI APP
# ==============================================================================
@asynccontextmanager
async def lifespan(app: FastAPI):
    await init_db()
    asyncio.create_task(tron_monitor_task())
    asyncio.create_task(eth_monitor_task())
    yield

app = FastAPI(title="Unified Crypto Monitor", lifespan=lifespan)

@app.get("/verify/{network}/{tx_hash}")
async def verify_tx(network: str, tx_hash: str, amount: float):
    conn = await asyncpg.connect(DB_URL)
    try:
        row = await conn.fetchrow(
            "SELECT * FROM crypto_transactions WHERE network = $1 AND tx_hash = $2 AND amount >= $3 * 0.99 AND amount <= $3 * 1.01",
            network.upper(), tx_hash, amount
        )
        if row: 
            logger.info(f"🎯 [API] SUCCESS Verification: {network.upper()} {tx_hash}")
            return {"success": True, "amount": float(row['amount']), "timestamp": row['timestamp']}
        
        logger.warning(f"🔍 [API] FAILED Verification: {network.upper()} {tx_hash} - Amount {amount} not found")
        return {"success": False, "message": "Transaction match not found"}
    finally:
        await conn.close()

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8080)
