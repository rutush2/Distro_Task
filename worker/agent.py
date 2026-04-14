import asyncio
import httpx
import psutil

LEADER_URL = "http://127.0.0.1:8000"
running_ids = set()



async def run_individual_worker(worker_id):
    print(f"🚀 Started background node: {worker_id}")
    async with httpx.AsyncClient() as client:
        while True:
            try:
                stop_check = await client.get(f"{LEADER_URL}/check_stop/{worker_id}")
                if stop_check.json().get("should_stop"):
                    print(f"🛑 Node {worker_id} shutting down...")
                    running_ids.remove(worker_id)
                    break

                stats = {
                    "worker_id": worker_id,
                    "ram_usage": psutil.virtual_memory().percent,
                    "cpu_usage": psutil.cpu_percent(),
                    "available_slots": 1
                }
                await client.post(f"{LEADER_URL}/heartbeat", json=stats)
            except Exception as e:
                print(f"❌ Node {worker_id} error: {e}")
            await asyncio.sleep(2)


async def manager():
    print("📡 Manager Active: Waiting for IDs from the API...")
    async with httpx.AsyncClient() as client:
        while True:
            try:
                response = await client.get(f"{LEADER_URL}/assign_id")
                data = response.json()
                wid = data.get("assigned_id")

                if wid and wid not in running_ids:
                    running_ids.add(wid)
                    asyncio.create_task(run_individual_worker(wid))
                    print(f"✅ Node {wid} added to this terminal. Total: {len(running_ids)}")

            except Exception:
                pass

            await asyncio.sleep(1)



if __name__ == "__main__":
    asyncio.run(manager())