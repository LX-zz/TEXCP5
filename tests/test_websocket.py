import time


def test_connect_to_room_with_valid_username(client):
    with client.websocket_connect("/ws/rooms/python?username=alice") as websocket:
        event = websocket.receive_json()

        assert event == {
            "type": "user_joined",
            "room_id": "python",
            "username": "alice",
        }
        assert client.get("/rooms/python/users").json() == {
            "room_id": "python",
            "users": ["alice"],
        }


def test_send_message_and_receive_response(client):
    with client.websocket_connect("/ws/rooms/python?username=alice") as websocket:
        websocket.receive_json()
        websocket.send_json({"type": "message", "text": "Всем привет"})

        assert websocket.receive_json() == {
            "type": "message",
            "room_id": "python",
            "username": "alice",
            "text": "Всем привет",
        }


def test_two_clients_in_same_room_receive_same_message(client):
    with client.websocket_connect("/ws/rooms/python?username=alice") as alice:
        alice.receive_json()
        with client.websocket_connect("/ws/rooms/python?username=bob") as bob:
            alice.receive_json()
            bob.receive_json()

            alice.send_json({"type": "message", "text": "Привет, Bob"})
            alice_message = alice.receive_json()
            bob_message = bob.receive_json()

            assert alice_message == bob_message
            assert bob_message == {
                "type": "message",
                "room_id": "python",
                "username": "alice",
                "text": "Привет, Bob",
            }


def test_users_from_different_rooms_do_not_receive_foreign_messages(client):
    with client.websocket_connect("/ws/rooms/python?username=alice") as python_ws:
        python_ws.receive_json()
        with client.websocket_connect("/ws/rooms/javascript?username=bob") as js_ws:
            js_ws.receive_json()

            python_ws.send_json({"type": "message", "text": "Python only"})
            assert python_ws.receive_json()["room_id"] == "python"

            js_ws.send_json({"type": "message", "text": "JS only"})
            js_message = js_ws.receive_json()

            assert js_message["room_id"] == "javascript"
            assert js_message["text"] == "JS only"


def test_too_long_message_returns_error(client):
    with client.websocket_connect("/ws/rooms/python?username=alice") as websocket:
        websocket.receive_json()
        websocket.send_json({"type": "message", "text": "x" * 301})

        assert websocket.receive_json() == {
            "type": "error",
            "detail": "Message is too long",
        }


def test_disconnected_user_is_removed_from_room_users(client):
    with client.websocket_connect("/ws/rooms/python?username=alice") as websocket:
        websocket.receive_json()
        assert client.get("/rooms/python/users").json()["users"] == ["alice"]

    time.sleep(0.01)
    assert client.get("/rooms/python/users").json()["users"] == []
