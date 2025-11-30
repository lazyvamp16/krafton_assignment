from flask import Flask, render_template, request
import time
from gevent import sleep
import threading
from flask_socketio import SocketIO, emit
from datetime import datetime
import random

app = Flask(__name__)
socketio = SocketIO(app)




#Lag for broadcasting clients positions in ms
LAG = 100


# Store all clients' cursors and user info
clients = {}  # { sid: {x, y, shape, color, name, score} }
coins = []  # List to store the positions of the coins
COLORS = ["red", "green", "blue", "purple", "orange", "pink"]


@app.route("/lag")
def lag():
    return str(LAG) +"ms"



@app.route("/")
def index():
    return render_template("index.html")



# Helper function to generate a new coin
def generate_coin():
    return {
        "x": random.randint(50, 750),
        "y": random.randint(50, 550),
        "size": 20,  # Coin size
    }



#For ever user a new polygon shape is issued
def polygon():
    count = 2 # The variable to be incremented
    def counter():
        nonlocal count # Declare 'count' as non-local
        count += 1    # Modify the 'count' in the enclosing scope
        return count  # Return the updated value
        
    return counter # Return the inner function

newPolygon = polygon()


# Add initial 3 coins and then continues to check at regular intervals (3 seconds)
# it starts a new background daemon thread.
def init_coins():
    while len(coins) < 3:
        coins.append(generate_coin())

    check_interval = 3  # Check every 3 seconds if coin is there or not
    coin_thread = threading.Thread(target=coin_checker, args=(check_interval,))
    # Setting the thread as a daemon - will automatically terminate when the main program exits.
    coin_thread.daemon = True
    coin_thread.start()


@socketio.on("connect")
def handle_connect():
    sid = request.sid
    print("Client connected:", sid)

    # Assign random shape, color, and initialize score
    clients[sid] = {
        "x": 300,
        "y": 300,
        "sides": newPolygon(),
        "color": random.choice(COLORS),
        "name": f"User-{sid[:5]}",  # Simple user name based on the sid
        "score": 0  # Initialize score to 0
    }

    # Send full state (including user list and coins) to new client
    emit("init_state", {"clients": clients, "coins": coins})

    # Notify all clients about the new user
    emit("new_client", {sid: clients[sid]}, broadcast=True)


def delayed_emit(sid, clients):
    seconds = LAG/1000
    sleep(seconds)  # Non-blocking sleep 
    emit("cursor_update", {"sid": sid, "data": clients[sid]}, broadcast=True)


@socketio.on("move_cursor")
def handle_move(data):
    sid = request.sid
    if sid in clients:
        clients[sid]["x"] = data["x"]
        clients[sid]["y"] = data["y"]
        clients[sid]["timestamp"] =  datetime.now().timestamp()*1000

        
        delayed_emit(sid, clients)
        #emit("cursor_update", {"sid": sid, "data": clients[sid]}, broadcast=True)

        # Check if any coin was collected by this user
        for coin in coins[:]:
            if (abs(clients[sid]["x"] - coin["x"]) < coin["size"] and 
                abs(clients[sid]["y"] - coin["y"]) < coin["size"]):
                # Coin collected, remove the coin
                coins.remove(coin)
                #print("coinremoved:", len(coins))
                # Increase the user's score when coin is collected
                clients[sid]["score"] += 1                 
                break  # Only one coin per move
        
        emit("update_coins", coins, broadcast=True)
        
        # If there are fewer than 3 coins, generate a new one
        #if len(coins) < 3:           
        #    coins.append(generate_coin())

        # Send the updated coins list to all clients
        
def coin_checker(interval_seconds):
    
    """
    Adds coins randomly
    Runs every few seconds, checks the count of coin, tries to maintain
    count of coins between 2 to 6 
    """
    while True:
        if len(coins) < 3:            
            coins.append(generate_coin())        
        time.sleep(interval_seconds)


@socketio.on("disconnect")
def handle_disconnect():
    sid = request.sid
    print("Client disconnected:", sid)

    if sid in clients:
        del clients[sid]
        time.sleep(0.2)
        # Tell everyone to remove this user's cursor
        emit("remove_client", sid, broadcast=True)




if __name__ == "__main__":
    
    # Initialize the coins list with 3 coins when the server starts    
    init_coins()    
    socketio.run(app, host="0.0.0.0", port=5000, debug=True)
