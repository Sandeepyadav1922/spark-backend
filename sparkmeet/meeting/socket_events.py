from sparkmeet.socket import sio, rooms
from datetime import datetime, timedelta
import httpx
import requests
import asyncio

# meeting_data = {
#     'PR_ROOM_CODE': 'ABC123',
#     'PR_TITLE': '',
#     'PR_DESCRITION': '',
#     'PR_CREATED_AT': '2026-07-17 06:01:19.334219',
#     'PR_MEETING_START_TIME': '2026-07-21 08:00:00.334219',
#     'PR_MEETING_END_TIME': '2026-07-21 18:59:00.334219',
#     'PR_PARTICIPANTS': {
#         '12345': {
#             'PR_ID': '12345',
#             'PR_NAME': 'Sandeep',
#             'PR_IS_OWNER': True
#         },
#         '12346': {
#             'PR_ID': '12346',
#             'PR_NAME': 'Pradeep',
#             'PR_IS_OWNER': False
#         },
#         '12347': {
#             'PR_ID': '12347',
#             'PR_NAME': 'Ranjan',
#             'PR_IS_OWNER': False
#         },
#         'hgfdk121': {
#             'PR_ID': 'hgfdk121',
#             'PR_NAME': 'Arif',
#             'PR_IS_OWNER': False
#         }
#     },
# }

# meeting_code = "O3QV4BRIY720"

async def get_meeting_data(room_id):

    url = f"http://test-apis.workobservers.com/workmeet-api/meeting-data"
    payload = {
        "CBT_REQUEST_DATA": {
            "PR_MEETING_CODE": room_id
        }
    }
    
    async with httpx.AsyncClient() as client:
        response = await client.post(url, json=payload)
        
        response.raise_for_status()
        return response.json()


meeting_data = None

@sio.event
async def connect(sid, environ, auth):
    print("Connected:", sid)
    # print("HTTP PATH:", environ.get("PATH_INFO"))

# @sio.on("validate_meeting")
# async def validate_meeting(sid, data):
#     room_id = data["roomId"]
#     userId = data["userId"]

#     print("roomId", room_id)
#     print("userId", userId)

#     if not room_id or not userId:
#         await sio.emit(
#             "validation_result",
#             {
#                 "success": False,
#                 "code": "CREDENCIALS_REQUIRED",
#                 "error": "MeetingId and Username Required"
#             },
#                 # to=sid
#             room=sid
#             )
#         await sio.disconnect(sid)
#         return

#     if room_id != meeting_data["PR_ROOM_CODE"]:
#         await sio.emit(
#             "validation_result",
#             {
#                 "success": False,
#                 "code": "INVALID_MEETING_ID",
#                 "error": "Meeting with this meeting code not exist"
#             },
#             # to=sid
#             room=sid
#             )
#         await sio.disconnect(sid)
#         return

#     for participants in meeting_data["PR_PARTICIPANTS"].values():
#         if participants["PR_Name"] != username:
#             await sio.emit(
#                 "validation_result",
#                 {
#                     "success": False,
#                     "code": "USER_NOT_ALLOWED",
#                     "error": "You are not allowed for this meeting by the owner"
#                 },
#                 # to=sid
#                 room=sid
#                 )
#             await sio.disconnect(sid)
#             return
    
#     meeting_dateTime = meeting_data["PR_MEETING_TIME"]
#     # meetingTime = backendData["meetingTime"]

#     # meeting_dateTime = datetime.strptime(
#     #     f"{meetingDate} {meetingTime}", "%d/%m/%Y %I:%M:%S %p"
#     # )
#     current_dateTime = datetime.now()
#     meeting_end = meeting_dateTime + timedelta(hours=3)
#     print("meeting_start", meeting_dateTime)
#     print("meeting_end", meeting_end)
    
#     if current_dateTime < meeting_dateTime:
#         await sio.emit(
#             "validation_result",
#             {
#                 "success": False,
#                 "code": "MEETING_NOT_STARTED",
#                 "error": "Meeting has not started yet"
#             },
#             # to=sid
#             room=sid
#             )
#         await sio.disconnect(sid)
#         return
    
#     if current_dateTime > meeting_end:
#         await sio.emit(
#             "validation_result",
#             {
#                 "success": False,
#                 "code": "MEETING_EXPIRED",
#                 "error": "Meeting has expired"
#             },
#             # to=sid
#             room=sid
#             )
#         await sio.disconnect(sid)
#         return
    
#     await sio.emit(
#         "validation_result",
#         {
#             "success": True,
#             "message": "Validation successfull"
#         }
#         )
#     await sio.disconnect(sid)
#     return

@sio.on("join_room")
async def join_room(sid, data):

    room_id = data.get("roomId")
    userId = data.get("userId")

    if not room_id or not userId:
        await sio.emit(
            "validation_result",
            {
                "success": False,
                "code": "CREDENCIALS_REQUIRED",
                "error": "MeetingId and Username Required"
            },
            room=sid
            )
        await sio.disconnect(sid)
        return
    
    # if room_id not in rooms:
    #     rooms[room_id] = {
    #         "host": sid,
    #         "meeting": meeting_data,
    #         "ownerJoined": False,
    #         "participants": {},
    #         "createdAt": datetime.now().strftime("%I:%M %p")
    #     }
    
    global meeting_data

    try:

        response = await get_meeting_data(room_id)
        meeting_data = response["DATA"]

    except httpx.HTTPError:
        print("error in data")
        await sio.emit(
            "validation_result",
            {
                "success": False,
                "code": "UNABLE_TO_FETCH",
                "error": "Unable to fetch meeting data"
            },
            room=sid
            )
        await sio.disconnect(sid)
        return
    
    if response.get("STATUS") != "SUCCESS":
        await sio.emit(
            "validation_result",
            {
                "success": False,
                "code": "INVALID_MEETING_ID",
                "error": "Meeting with this meeting code not exist"
            },
            room=sid
            )
        await sio.disconnect(sid)
        return
    
    participant = meeting_data["PR_PARTICIPANTS"].get(userId)

    if not participant:
        await sio.emit(
            "validation_result",
            {
                "success": False,
                "code": "USER_NOT_ALLOWED",
                "error": "You are not allowed for this meeting by the owner"
            },
            room=sid
            )
        await sio.disconnect(sid)
        return
    
    username = participant["PR_NAME"]
    is_Owner = participant["PR_IS_OWNER"]
    user_id = participant["PR_ID"]

    meeting_dateTime = datetime.fromisoformat(
        meeting_data["PR_START_TIME"],
    ).replace(tzinfo=None)

    meeting_end_time = datetime.fromisoformat(
        meeting_data["PR_END_TIME"],
    ).replace(tzinfo=None)

    current_dateTime = datetime.now()
    
    # if current_dateTime < meeting_dateTime:
    #     await sio.emit(
    #         "validation_result",
    #         {
    #             "success": False,
    #             "code": "MEETING_NOT_STARTED",
    #             "error": "Meeting has not started yet"
    #         },
    #         # to=sid
    #         room=sid
    #         )
    #     await sio.disconnect(sid)
    #     return
    

    # if current_dateTime > meeting_end_time:

    # if current_dateTime > meeting_end:
    #     await sio.emit(
    #         "validation_result",
    #         {
    #             "success": False,
    #             "code": "MEETING_EXPIRED",
    #             "error": "Meeting has expired"
    #         },
    #         # to=sid
    #         room=sid
    #         )
    #     await sio.disconnect(sid)
    #     return
    
    await sio.emit(
        "validation_result",
        {
            "success": True,
            "message": "Validation successfull",
            "userId": user_id,
            "username": username,
            "isOwner": is_Owner
        },
        room=sid
        )
    
    if room_id not in rooms:
        rooms[room_id] = {
            "host": sid,
            "meeting": meeting_data,
            "ownerJoined": False,
            "participants": {},
            "createdAt": datetime.now().strftime("%I:%M %p")
        }
    
    rooms[room_id]["participants"][sid] = {
        "userId": user_id,
        "username": username,
        "isOwner": is_Owner,
        "cameraOn": True,
        "micOn": True
    }

    existing_users = []
    
    for participant_sid, participant_data in rooms[room_id]["participants"].items():

        if participant_sid == sid:
            continue
        existing_users.append({
            "socketId": participant_sid,
            "userId": participant_data["userId"],
            "username": participant_data["username"],
            "isOwner": participant_data["isOwner"],
            "cameraOn": participant_data["cameraOn"],
            "micOn": participant_data["micOn"]
        })

    await sio.enter_room(
        sid,
        room_id
    )

    await sio.emit(
        "existing_users",
        {
            "participants": existing_users
        },
        room=sid
    )

    if participant["PR_IS_OWNER"]:
        rooms[room_id]["ownerJoined"] = True
        await sio.emit(
            "owner_joined",
            {
                "socketId": sid,
                "userId": user_id,
                "username": username,
                "isOwner": is_Owner,
                "ownerJoined": rooms[room_id]["ownerJoined"],
                "message": "Joined as host",
            },
            room=room_id
        )

        print("owner_joined")

    await sio.emit(
        "owner_status",
        {
            "ownerJoined": rooms[room_id]["ownerJoined"],
        },
        to=sid
    )

    await sio.emit(
        "user_joined",
        {
            "socketId": sid,
            "userId": user_id,
            "username": username,
            "owner": is_Owner,
        },
        room = room_id,
        skip_sid = sid
    )
    print("Joined user", data)

@sio.on("meeting_start")
async def meeting_start(sid, data):
    
    room_id = data["roomId"]

    await asyncio.sleep(2 * 60 * 60)

    await sio.emit(
        "meeting_warning",
        {
            "success": True,
            "warning": "Meeting has completed 2 hours"
        },
        room=room_id
    )

@sio.on("send_messages")
async def send_messages(sid, data):
    room_id = data["roomId"]
    message = data["message"]
    replyTo = data["replyTo"]
    username = rooms[room_id]["participants"][sid]["username"]
    currTime = datetime.now().strftime("%I:%M %p")
    await sio.emit(
        "receive_messages",
        {
            "message": message,
            "socketId": sid,
            "username": username,
            "currTime": currTime,
            "replyTo": replyTo
        },
        room=room_id
    )

@sio.on("typing")
async def typing(sid, data):
    await sio.emit(
        "typing",
        {
            "username": data["username"]
        },
        room=data["roomId"],
        skip_sid=sid
        )

@sio.on("stop_typing")
async def stop_typing(sid, data):
    await sio.emit(
        "stop_typing",
        {
            "username": data["username"]
        },
        room=data["roomId"],
        skip_sid=sid
        )

@sio.on("offer")
async def offer(sid, data):
    await sio.emit(
        "offer",
        {
            "offer": data["offer"],
            "socketId": sid,
            "username": data["username"]
        },
        room=data["targetSocketId"]
    )

@sio.on("answer")
async def answer(sid, data):

    await sio.emit("answer", {
        "socketId": sid,
        "answer": data["answer"]
    },
    room=data["targetSocketId"]
    )

@sio.on("ice_candidate")
async def ice_candidate(sid, data):

    await sio.emit("ice_candidate", {
        "socketId": sid,
        "candidate": data["candidate"]
    },
    room=data["targetSocketId"]
    )

@sio.on("camera_toggle")
async def camera_toggle(sid, data):
    
    room_id=data["roomId"]
    rooms[room_id]["participants"][sid]["cameraOn"] = data["cameraOn"]

    await sio.emit(
        "camera_toggle",
        {
            "socketId": sid,
            "cameraOn": data["cameraOn"],
            "username": data["username"]
        },
        room=room_id,
        skip_sid=sid,
        )

@sio.on("mic_toggle")
async def camera_toggle(sid, data):
    
    room_id = data["roomId"]
    rooms[room_id]["participants"][sid]["micOn"] = data["micOn"]

    await sio.emit(
        "mic_toggle",
        {
            "socketId": sid,
            "cameraOn": data["micOn"],
            "username": data["username"]
        },
        room=room_id,
        skip_sid=sid,
        )

@sio.event
async def disconnect(sid, reason):
    print("client disconnected", sid)

    for room_id in list(rooms.keys()):

        room = rooms.get(room_id)

        if room is None:
            continue

        if sid not in room["participants"]:
            continue

        if sid in rooms[room_id]["participants"]:

            participant = rooms[room_id]["participants"].get(sid)

            del rooms[room_id]["participants"][sid]
            
            if participant and participant["isOwner"]:
                rooms[room_id]["ownerJoined"] = False
                await sio.emit(
                    "owner_left",
                    {
                        "ownerJoined": rooms[room_id]["ownerJoined"],
                        "message": "host has left the meeting",
                    },
                    room=room_id
                    )
                print("host has left")
    
            await sio.emit(
                "user_left",
                {
                    "socketId": sid,
                    "username": participant["username"],
                    "owner": participant["isOwner"]
                },
                room=room_id
                )

            if room_id in rooms and not rooms[room_id]["participants"]:
                del rooms[room_id]

            break
