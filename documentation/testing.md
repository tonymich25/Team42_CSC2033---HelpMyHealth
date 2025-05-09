**Testing Methodologies**
* Pytest
* Manual testing done near the end of development.
* Google Lighthouse audits for user interface testing


**Index Page**

| **Test**                | **Expected Outcome**                           | **Test Data** | **Actual Outcome** | **Justification**                                       |
|-------------------------|------------------------------------------------|---------------|--------------------|---------------------------------------------------------|
| **Rendering page.**     | The page shows when the user opens the website | N/A           | As expected.       | User cannot access website if the page does not render. |
| **Get Started button.** | Renders the registration page.                 | N/A           | As expected.       | Users need a way to access the register page.           |
| **Sign In button.**     | Renders the login page.                        | N/A           | As expected.       | Users need a way to access the login page.              | 

**Registration Page**

| **Test Description**                  | **Expected Outcome**                                                                                                      | **Test Data**                                           | **Actual Outcome** | **Justification**                                                            |
|---------------------------------------|---------------------------------------------------------------------------------------------------------------------------|---------------------------------------------------------|--------------------|------------------------------------------------------------------------------|
| **Already existing email address.**   | Message about email already in use.                                                                                       | "test@email.com" account created then email used again. | As expected.       | The sane email address should not be able to be used twice.                  |
| **Invalid email address.**            | Message about email requiring "@" and "."                                                                                 | "testemail "                                            | As expected.       | A valid email address must have the correct characters.                      |
| **Invalid first name.**               | Message about name only having letters or hyphens.                                                                        | "1234"                                                  | As expected.       | If a name is misinterpreted for an integer this could cause issues later on. |
| **Invalid last name.**                | Message about name only having letters or hyphens.                                                                        | "1234"                                                  | As expected.       | If a name is misinterpreted for an integer this could cause issues later on. | 
| **Invalid phone number.**             | Renders the registration page.                                                                                            | "12345"                                                 | As expected.       | A number cannot be contacted if it is invalid.                               |
| **Invalid password.**                 | Message about password requiring uppercase letter, lowercase letter, digit, special character and being a certain length. | "password"                                              | As expected.       | Password must be strong to prevent security issues.                          | 
| **Password not the same as confirm.** | Message about passwords needing to be the same.                                                                           | "Password1!" and "Password2!"                           | As expected.       | The password must be verified to ensure it is what the user thinks it is.    | 
| **Valid details.**                    | User added to database and redirected to login page.                                                                      | Valid details e.g "test@email.com" and "Password1!"     | As expected.       | Users must be able to create an account with valid details.                  |

**Login Page**

| **Test Description**            | **Expected Outcome**                                          | **Test Data**                      | **Actual Outcome** | **Justification**                                                         |
|---------------------------------|---------------------------------------------------------------|------------------------------------|--------------------|---------------------------------------------------------------------------|
| **Incorrect email address.**    | Message about incorrect details and an attempt being used up. | "incorrect@email.com"              | As expected.       | An incorrect email address should not allow access to the website.        |
| **Incorrect password.**         | Message about incorrect details and an attempt being used up. | "password"                         | As expected.       | Access should only be granted when a correct password is given.           |
| **Incorrect password 3 times.** | Redirect to locked account page.                              | "password"                         | As expected.       | This would prevent brute force attacks.                                   | 
| **Unlock account.**             | Redirect to login page with 3 more attempts.                  | N/A                                | As expected.       | Users need a way to unlock the account otherwise they'd be stuck forever. |
| **Correct details.**            | Redirect to account page.                                     | "test@email.com" and "Password1!"  | As expected.       | User should be able to access the website with correct details.           |

**Home Page**

| **Test Description**    | **Expected Outcome**                                                     | **Test Data**  | **Actual Outcome** | **Justification**                                               |
|-------------------------|--------------------------------------------------------------------------|----------------|--------------------|-----------------------------------------------------------------|
| **Viewing page.**       | Page should display XP, any existing habits and the create habit button. | N/A            | As expected.       | The user needs to be able to view their habits and total XP.    |
| **Creating a habit.**   | Habit shows up on the page with the given details.                       | "HabitName"    | As expected.       | The user needs to be able to see the habit.                     |
| **Editing a habit.**    | Habit name changes on screen and in database.                            | "NewHabitName" | As expected.       | Habits need to be editable incase the user makes a mistake.     |
| **Deleting a habit.**   | Habit no longer shown on screen and removed from database.               | N/A            | As expected.       | Habits need to be deletable incase the user no longer needs it. |
| **Completing a habit.** | Habit date shows green and 10XP added.                                   | N/A            | As expected.       | Daily habits need to be trackable and give a reward.            |

**Account Page**

| **Test Description**                                                     | **Expected Outcome**                                                                   | **Test Data**                   | **Actual Outcome**                                          | **Justification**                                                                            |
|--------------------------------------------------------------------------|----------------------------------------------------------------------------------------|---------------------------------|-------------------------------------------------------------|----------------------------------------------------------------------------------------------|
| **Viewing page.**                                                        | Page should show user's username, XP, level, calculator, graph and calculator results. | N/A                             | As expected.                                                | The details need to be rendered for the user to see.                                         |
| **Calories & BMI Calculator.**                                           | Calculator results change based on the calculator inputs, graph updates.               | N/A                             | As expected.                                                | User should be able to see their recommended weight loss and daily calories.                 |
| **Update password with invalid password.**                               | Message about password requirements.                                                   | "Password"                      | Password allowed. Added validator to form then as expected. | Password validators should be the same as registering.                                       |
| **Update password with different new password to confirm new password.** | Password not updated.                                                                  | "Password123!" and "Password2!" | As expected.                                                | The password must be verified to ensure it is what the user thinks it is.                    | 
| **Update password.**                                                     | User should be able to log in with the new password.                                   | "Password2!"                    | As expected.                                                | User should be able to update their password if they want to.                                |
| **Delete account with wrong password.**                                  | Account should not be deleted.                                                         | "Password123!"                  | As expected.                                                | User should not be able to delete account without knowing the password for security reasons. |
| **Delete account.**                                                      | Account should be deleted.                                                             | "Password2!"                    | As expected.                                                | User should be able to delete their account if they want to.                                 |

**Workouts Page**

| **Test Description**    | **Expected Outcome**                                                                            | **Test Data**          | **Actual Outcome** | **Justification**                                                     |
|-------------------------|-------------------------------------------------------------------------------------------------|------------------------|--------------------|-----------------------------------------------------------------------|
| **Viewing page.**       | Page should display daily workouts, adding workout section and the gym map with their location. | N/A                    | As expected.       | The page needs to display the right information.                      |
| **Adding workout.**     | Workout shows up on the right day and remains there even after leaving the page.                | Selected from choices. | As expected.       | User should be able to add workouts to keep track of.                 |
| **Completing workout.** | Workout shows as completed and XP increased by 50 on other pages.                               | N/A                    | As expected.       | User should be rewarded for completing workouts.                      |
| **Deleting workout.**   | Workout removed from page and does not show up when refreshing.                                 | N/A                    | As expected.       | User should be able to delete workouts incase they change their mind. |
| **Interactive map.**    | Map should show the user's location, be interactive and highlight nearby gyms.                  | N/A                    | As expected.       | User should be able to find nearby gyms.                              |

**Communities Page**

| **Test Description**         | **Expected Outcome**                                                                      | **Test Data**                             | **Actual Outcome** | **Justification**                                                      |
|------------------------------|-------------------------------------------------------------------------------------------|-------------------------------------------|--------------------|------------------------------------------------------------------------|
| **Viewing page.**            | Page should display created communities, joined communities and able to join communities. | N/A                                       | As expected.       | The page needs to display the communities so the user can access them. |
| **Creating a community.**    | Community should show up with the given details.                                          | None specific text for community details. | As expected.       | The user should be able to create a community for other users to join. |
| **Join existing community.** | Community should show up in users joined communities section.                             | N/A                                       | As expected.       | User should be able to join communities created by other users.        |
| **Filter communities.**      | Only communities of the given filter should be shown.                                     | Exercise & Gym filter.                    | As expected.       | Communities can be filtered to narrow down a search.                   |

**Individual Community Page**

| **Test Description**      | **Expected Outcome**                                                        | **Test Data**                          | **Actual Outcome**                                                                 | **Justification**                                            |
|---------------------------|-----------------------------------------------------------------------------|----------------------------------------|------------------------------------------------------------------------------------|--------------------------------------------------------------|
| **Viewing page.**         | Page should display created description, daily challenge and message board. | N/A                                    | As expected.                                                                       | The page needs to display the community details.             |
| **Creating a post.**      | Post should be added to board with given details.                           | Title: "Post", Body: "This is a post." | Post title and body were still encrypted, as expected once decrypted in HTML file. | The user should be able to add posts for other users to see. |
| **Updating a post.**      | Updated details should show on the page.                                    | Title: "New title", Body: "New body"   | As expected.                                                                       | User should be able to update posts incase of a mistake.     |
| **Deleting a post.**      | Post no longer shown.                                                       | N/A                                    | As expected.                                                                       | User should be able to delete their own posts.               |
| **Updating a community.** | Community details are updated with new details.                             | Changed name to "New Name"             | As expected.                                                                       | User should be able to update the community details.         |
| **Deleting a community.** | Community should no longer show up in the explore page.                     | N/A                                    | As expected.                                                                       | User should be able to delete the community.                 |

**Meals Page**

| **Test Description**       | **Expected Outcome**                                                                                                  | **Test Data**       | **Actual Outcome**     | **Justification**                                                                  |
|----------------------------|-----------------------------------------------------------------------------------------------------------------------|---------------------|------------------------|------------------------------------------------------------------------------------|
| **Viewing page.**          | Page should display calorie data matching the account page, meal plans and water intake.                              | N/A                 | As expected.           | User should be able to see their stored calorie data, meal plans and water intake. |
| **Add meal.**              | Meal shows with correct details on the correct day, calories added to calories eaten and deducted from calories left. | "Toast" and 5 kcal. | As expected.           | The user should be able to track their meals and the header should update.         |
| **Deleting meal.**         | Meal no longer shows on the page and calories go back to what they were before adding.                                | N/A                 | As expected.           | User should be able to delete meals incase of a mistake.                           |
| **Setting water goal.**    | Water display updates so that the glasses match the value and new goal saves to database.                             | 5 litre goal.       | As expected.           | The glasses should correctly correspond to the value and round up if needed.       |
| **Updating water intake.** | Glasses turn blue and value saves to database.                                                                        | 3500ml              | As expected.           | The goals need to correctly fill and the value needs to match.                     |

**Information Page**

| **Test Description**       | **Expected Outcome**                                                         | **Test Data**       | **Actual Outcome**     | **Justification**                                                           |
|----------------------------|------------------------------------------------------------------------------|---------------------|------------------------|-----------------------------------------------------------------------------|
| **Viewing page.**          | Page should display information about the website's purpose and the UN goal. | N/A                 | As expected.           | This information is very important and so it must be ensured that it shows. |

**Security Page**

| **Test Description**                                    | **Expected Outcome**                           | **Test Data** | **Actual Outcome** | **Justification**                          |
|---------------------------------------------------------|------------------------------------------------|---------------|--------------------|--------------------------------------------|
| **Only a security user can access the security page.**  | Security user can view event information.      | N/A           | As expected.       | Security page could hold sensitive data.   |
| **Non-security users cannot access the security page.** | Accessing security page by url is not allowed. | N/A           | As expected.       | Security page could hold sensitive data.   |

**Admin Page**

| **Test Description**                              | **Expected Outcome**                                   | **Test Data**       | **Actual Outcome**     | **Justification**                                                       |
|---------------------------------------------------|--------------------------------------------------------|---------------------|------------------------|-------------------------------------------------------------------------|
| **Admin user can access the admin page.**         | Admin user can view and edit the database information. | N/A                 | As expected.           | This is essential for security as only admins should have this ability. |
| **Non-admin users cannot access the admin page.** | Accessing admin page by url is not allowed.            | N/A                 | As expected.           | This is essential for security as only admins should have this ability. |


**Logging Out**

| **Test Description** | **Expected Outcome**                   | **Test Data**       | **Actual Outcome**     | **Justification**                                    |
|----------------------|----------------------------------------|---------------------|------------------------|------------------------------------------------------|
| **Logging out.**     | User is unloaded and login page shown. | N/A                 | As expected.           | This is essential incase a new user wants to log in. |


**User Interface Testing Using Google Lighthouse Audits**

| **Page**        | **Performance** | **Accessibility** | **Best Practices** | **SEO** |
|-----------------|-----------------|-------------------|--------------------|---------|
| **Index**       | 100             | 91                | 100                | 91      |
| **Register**    | 100             | 93                | 100                | 91      |
| **Login**       | 99              | 94                | 78                 | 91      |
| **Home**        | 99              | 77                | 100                | 90      | 
| **Account**     | 100             | 86                | 100                | 91      |
| **Workout**     | 100             | 84                | 78                 | 90      | 
| **Communities** | 100             | 78                | 100                | 82      | 
| **Meals**       | 98              | 84                | 100                | 90      |
| **Information** | 100             | 91                | 100                | 91      |
