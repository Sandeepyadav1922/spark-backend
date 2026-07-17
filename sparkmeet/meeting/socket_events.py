from sparkmeet.socket import sio, rooms
from datetime import datetime, timedelta
import asyncio

backendData = {
    "meetingId": "ABC123",
    "owner": "rahul",
    "participants": [
        "rahul",
        "sandeep",
        "rakesh",
        "priya"
    ],
    "meetingDate": "17/07/2026",
    "meetingTime": "04:20:30 pm"
}

@sio.event
async def connect(sid, environ, auth):
    print("Connected:", sid)
    # print("HTTP PATH:", environ.get("PATH_INFO"))

@sio.on("validate_meeting")
async def validate_meeting(sid, data):
    room_id = data["roomId"]
    username = data["username"]

    if not room_id or not username:
        await sio.emit(
            "validation_result",
            {
                "success": False,
                "code": "CREDENCIALS_REQUIRED",
                "error": "MeetingId and Username Required"
            },
                # to=sid
            room=sid
            )
        await sio.disconnect(sid)
        return

    if room_id != backendData["meetingId"]:
        await sio.emit(
            "validation_result",
            {
                "success": False,
                "code": "INVALID_MEETING_ID",
                "error": "Meeting with this meeting code not exist"
            },
            # to=sid
            room=sid
            )
        await sio.disconnect(sid)
        return

    if username not in backendData["participants"]:
        await sio.emit(
            "validation_result",
            {
                "success": False,
                "code": "USER_NOT_ALLOWED",
                "error": "You are not allowed for this meeting by the owner"
            },
            # to=sid
            room=sid
            )
        await sio.disconnect(sid)
        return
    
    meetingDate = backendData["meetingDate"]
    meetingTime = backendData["meetingTime"]

    meeting_dateTime = datetime.strptime(
        f"{meetingDate} {meetingTime}", "%d/%m/%Y %I:%M:%S %p"
    )
    current_dateTime = datetime.now()
    meeting_end = meeting_dateTime + timedelta(hours=3)
    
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
            "message": "Validation successfull"
        }
        )
    await sio.disconnect(sid)
    return

@sio.on("join_room")
async def join_room(sid, data):

    room_id = data.get("roomId")
    username = data.get("username")

    if room_id not in rooms:
        rooms[room_id] = {
            "host": sid,
            "owner": backendData["owner"],
            "ownerJoined": False,
            "participants": {},
            "createdAt": datetime.now().strftime("%I:%M %p")
        }

    rooms[room_id]["participants"][sid] = {
        "username" : username
    }

    existing_users = []

    for participant_sid, participant in rooms[room_id]["participants"].items():

        if participant_sid == sid:
            continue
        existing_users.append({
            "socketId": participant_sid,
            "username": participant["username"]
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

    if username == rooms[room_id]["owner"]:
        rooms[room_id]["ownerJoined"] = True
        await sio.emit(
            "owner_joined",
            {
                "ownerJoined": True,
                "success": True,
                "message": "Host Has Joined",
                "owner": rooms[room_id]["owner"]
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
            "username": username,
            "owner": rooms[room_id]["owner"],
            "socketId": sid
        },
        room = room_id,
        skip_sid = sid
    )
    print("Joined user", data)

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
    # print("typing", data)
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

meeting_id = backendData["meetingId"]

@sio.on("meeting_start")
async def meeting_timer(sid, data):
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

    await asyncio.sleep(1 * 60 * 60)

    await sio.emit(
        "meeting_ended",
        {
            "success": True,
            "message": "Meeting has ended automatically due to overtime"
        },
        room=room_id
    )
    await sio.disconnect(sid)
    print("disconnected automatically")
    return

@sio.event
async def disconnect(sid, reason):
    print("client disconnected", sid)

    for room_id in list(rooms.keys()):

        if sid in rooms[room_id]["participants"]:

            username = rooms[room_id]["participants"][sid]["username"]

            del rooms[room_id]["participants"][sid]
            
            if username == rooms[room_id]["owner"]:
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
                    "username": username,
                    "owner": rooms[room_id]["owner"]
                },
                room=room_id
                )

            if not rooms[room_id]["participants"]:
                del rooms[room_id]

            break
