**Main**
* Database and data handling - The software is able to access a database for user, workout, diet and community information.
* The application uses a self-signed certificate for HTTPS.

**Security and Errors**
* User events such as failed login attempts are saved to a log file.
* Latest IP, previous IP, latest login and previous login are saved to the database.
* The security page displays the logged events to make sure non-repudiation is followed.
* User passwords and locations are hashed.
* The system contains explicit error handling for errors, such as Bad Request, Not Found, and Internal server error, as well as for malicious attacks.
* Security headers are implemented with a content security policy to block external scripts but still allow the designs to remain the same.
* User data, such as workout plans and diets, is encrypted.

**Admin Page**
* The system requires user authentication to access restricted data.
* Users with admin roles can access the security page/log. 

**Register and Login Pages**
* Users can register an account by providing their email, name and password.
* Only logged-in users can access the home, account, workout, community, meal and information pages.
* A user is locked out after 3 failed login attempts.
* CAPTCHA verification for login.

**Home Page**
* Add a habit tracker feature - The user can add a habit, edit the habit name/icon, and delete a habit.
* Track habit - Users can track habits by ticking off the day of the week. Ticking off a day increases the user's XP.

**Account Page**
* The page displays the user's summary statistics (main account details, XP level, main health statistics).
* Calculator feature - Calculates maintenance calories and BMI based on user inputs (weight, height, age, activity level).
* Update password feature - The user can update their password.
* Delete account feature - The user can delete their account.
* The page displays a graph of the user's progress with their weight changes.

**Workout Page**
* Customise weekly workout plan feature - The user can set a workout for each day, with a category and difficulty level.
* Completing a workout increases the user's XP.
* The user can delete a workout or undo a completed workout. 
* Find a nearby gym feature - The user can use an interactive map to find a gym near their location.

**Community Page**
* Create a community feature - The user can create their own community.
* Join or leave a community feature - The user can join any community that they have not created. The user can leave any community as long as they are not the creator of that community.
* Filter communities feature - The user can filter through existing communities based on category and difficulty level.
* Message board feature - Each individual community page features a message board where users can create, update, and delete posts.

**Meal Page**
* The page displays daily meal statistics (calorie and water intake).
* Log daily meals feature - The user can log their daily meals and how many calories have been consumed for each meal.
* Log daily water intake feature - The user can set a water intake goal and log their daily water intake.

**Information Page**
The page displays summary information and facts related to UNSDG Goal 3.4, informing the user of the importance of maintaining their health. 