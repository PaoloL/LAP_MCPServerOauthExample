import httpx
import asyncio

async def test_server():
    async with httpx.AsyncClient() as client:
        # Test the hello_world skill
        response = await client.post(
            "http://localhost:4000/skills/hello_world",
            json={"input": "hello"}
        )
        print(f"Response: {response.json()}")

if __name__ == "__main__":
    asyncio.run(test_server())