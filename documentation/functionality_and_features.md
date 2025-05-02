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

**Register and Login Pages**
* Users can register an account by providing their email, name and password.
* Only logged-in users can access the home, account, workout, community, meal and information pages.
* A user is locked out after 3 failed login attempts.
* CAPTCHA verification for login.

**Home Page**
* Add a habit tracker feature.
* User gains XP by ticking off the habit trackers.

**Account Page**
* Calculator feature, calculates maintenance calories and BMI based on user inputs (weight, height, age, activity level).
* Update password and delete account features.
* Page displays a graph of the user's progress with weight changes.

**Workout Page**
* Customise weekly workout plan feature.
* Find a nearby gym - interactive map feature.

**Community Page**
* Create a community feature.
* Join a community feature.
* Filter communities feature.
* Message board feature on individual community pages.

**Meal Page**
* Log daily meals feature.
* Log daily water intake feature.

**Information Page**
* Displays information related to UNSDG Goal 3.4. 