# CSC2033_Team42_24-25

Steps for accessing the app:
1. Close the repository
2. Make sure you have Docker installed, if not it can be downloaded from here:
https://www.docker.com/
3. Run these commands in the terminal to ensure the database
tables are properly created: 
* flask db init
* flask db migrate
* flask db upgrade
4. Run these commands to create and run the Docker images:
* docker build -t helpmyhealth .
* docker compose up
5. Access the website at http://127.0.0.1:5001