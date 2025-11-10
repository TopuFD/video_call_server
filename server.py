# server.py
import socketio
import eventlet

sio = socketio.Server(cors_allowed_origins='*', async_mode='eventlet')
app = socketio.WSGIApp(sio)

rooms = {}  # {room_id: [sid1, sid2]}

@sio.event
def connect(sid, environ):
    print(f"Connected: {sid}")

@sio.event
def disconnect(sid):
    print(f"Disconnected: {sid}")
    for room_id, clients in list(rooms.items()):
        if sid in clients:
            clients.remove(sid)
            sio.emit('user-left', {'sid': sid}, room=room_id, skip_sid=sid)
            if not clients:
                del rooms[room_id]

@sio.on('join')
def on_join(sid, room_id):
    print(f"{sid} joining {room_id}")
    sio.enter_room(sid, room_id)

    if room_id not in rooms:
        rooms[room_id] = []
    if sid not in rooms[room_id]:
        rooms[room_id].append(sid)

    sio.emit('user-joined', {'sid': sid}, room=room_id, skip_sid=sid)

    # If 2 users → send 'ready' to both
    if len(rooms[room_id]) == 2:
        sio.emit('ready', room=room_id)
        print(f"READY sent to room {room_id}")

# Forward signaling
@sio.on('offer')
def on_offer(sid, data):
    room_id = data.get('room')
    if room_id in rooms:
        sio.emit('offer', data, room=room_id, skip_sid=sid)

@sio.on('answer')
def on_answer(sid, data):
    room_id = data.get('room')
    if room_id in rooms:
        sio.emit('answer', data, room=room_id, skip_sid=sid)

@sio.on('candidate')
def on_candidate(sid, data):
    room_id = data.get('room')
    if room_id in rooms:
        sio.emit('candidate', data, room=room_id, skip_sid=sid)

@sio.on('leave')
def on_leave(sid, room_id):
    if room_id in rooms and sid in rooms[room_id]:
        sio.leave_room(sid, room_id)
        rooms[room_id].remove(sid)
        sio.emit('user-left', {'sid': sid}, room=room_id, skip_sid=sid)
        if not rooms[room_id]:
            del rooms[room_id]

if __name__ == '__main__':
    print("Server running on http://10.10.10.37:3000")
    eventlet.wsgi.server(eventlet.listen(('10.10.10.37', 3000)), app)
