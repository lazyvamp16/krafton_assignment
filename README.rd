#PYTHON SETUP: python 3.11.5 was used for development
$pip install flask_socketio gevent flask 

#HOW TO START THE SERVER:
$python .\app.py

#HOW To launch new clients:
> http://localhost:5000
> Every browser window will be a new user/client & will be assigned a polygon shape and color.


#LAG SIMULATION 

#SERVER LAG - In app.py, find LAG and set the value to 200 as shown:
#Lag for broadcasting clients positions in ms
LAG = 100

#CLIENT LAG - In index.html, find LAG and set the value to 200 as shown:
const LAG = 100;  // ms lag while sending data 


#INTERPOLATION - enable client side interpolation in index.html
const INTERPOLATE = true;
const INTERPOLATION_DELAY = 100; // game play interval real time


#CODE:
#Server side code is written in Python, for clients Python package #Flask has been used.
#Flask provides REST Services and websocket communication between #browser and server. 
#Flask client Template is in - Javascript, css, html 
