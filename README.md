**dock# CSC2033_Team42_24-25**

Repository:
https://github.com/newcastleuniversity-computing/CSC2033_Team42_24-25

Steps for accessing the app:
1. Close the repository
2. Make sure you have Docker installed, if not it can be downloaded from here:
https://www.docker.com/
3. Run these commands to create and run the Docker images as well as the database:
* docker build -t helpmyhealth .
* docker compose up
* In a separate terminal run docker ps to find the ID of the app container.
* docker exec -it [container ID] bash
* flask db init
* flask db migrate
* flask db upgrade
4. Access the website at http://127.0.0.1:5001

**Mapping Criteria to Codebase**

| **Criteria** | **Where to Find It (File Paths, Links, or Explanations)**                                                         |
|--------------|-------------------------------------------------------------------------------------------------------------------|
| **Team Standards: Cohesion**                 | documentation/standards_document.md                                                                               |
| **Team Standards: Documentation**            | documentation/standards_document.md<br/><br/>Docstrings and inline comments are included for classes and methods. |
| **Team Standards: Version Control Workflow** | documentation/standards_document.md<br/><br/>Github repository CSC2033_Team42_24-25.                              |
| **Design & Structure**                       | documentation/standards_document.md                                                                               |
| **GUI: Clever and Interesting Design**       | documentation/GUI.zip                                                                                             |
| **Testing Documentation**                    | Pytests can be found in testing folder<br/><br/>Manual tests can be found in documentation/testing.md             |
| **Functionality and Features**               | documentation/functionality_and_features.md                                                                       |


**Contribution Matrix (Create, Modifty, Test, Review**

| **Criteria**                        | **Lojen Al Abbas** | **Carl Andre** | **Angath Gujral** | **Jake Johnson** | **Anthony Mikhaiel** | **Jamie Todd** | **Claudia Wong** |
|-------------------------------------|--------------------|----------------|-------------------|------------------|----------------------|----------------|------------------|
| **Database**                        | -                  | C              | -                 | M                | -                    | M              | -                |
| **Security and Errors**             | -                  | -              | -                 | -                | M                    | C, T           | -                |
| **Access Control**                  | -                  | -              | -                 | -                | C                    | C              | -                |
| **Register and Login**              | M                  | M              | C                 | M                | -                    | M              | M                |
| **Home Page and Features**          | M                  | M              | M                 | -                | C                    | -              | R                |
| **Account Page and Features**       | C                  | -              | -                 | M                | -                    | -              | -                |
| **Workout Page and Features**       | M                  | C              | -                 | M                | -                    | -              | M                |
| **Community Page and Features**     | -                  | M              | -                 | M                | C                    | -              | M                |
| **Meal Page and Features**          | C                  | M              | M                 | -                | -                    | -              | M                |
| **Information Page**                | -                  | -              | -                 | -                | -                    | M              | C                |
| **GUI, Design**                     | C                  | -              | -                 | -                | -                    | -              | M                |
| **Testing and Automated Workflows** | -                  | C              | C                 | -                | -                    | C              | M                |
