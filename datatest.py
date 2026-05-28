# import asyncio
# from database import db

# async def test():
#     users = db.users

#     result = await users.find_one()

#     print(result)

# asyncio.run(test())
import asyncio

from database import db
from passwordhashing import hash_password

async def create_user():

    users = db.users

    hashed = hash_password("mypass")

    result = await users.insert_one({
        "name": "Rahul Sharma",
        "email": "rahul@example.com",
        "password_hash": hashed,
        "role": "patient"
    })

    print("Inserted ID:", result.inserted_id)

asyncio.run(create_user())