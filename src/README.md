# Mergington High School Activities API

A FastAPI application for viewing and managing extracurricular activity registrations.

## Features

- View all available extracurricular activities
- Sign up for activities as an authenticated teacher
- View participant lists without signing in

## Getting Started

1. Install the dependencies:

   ```
   pip install -r requirements.txt
   ```

2. Create the first teacher account. Usernames and salted PBKDF2 password hashes are stored in the local `src/teachers.json` file; passwords are never saved as plain text.

   ```
   python -m src.create_teacher
   ```

   Repeat this command to add additional teachers. The credentials file is excluded from Git.

3. Run the application:

   ```
   uvicorn src.app:app --reload
   ```

4. Open http://localhost:8000. Visitors can view activities and participants; teachers can sign in from the account icon to manage registrations.

For HTTPS deployments, set `COOKIE_SECURE=true` so the session cookie is sent only over HTTPS. Teacher sessions expire after eight hours and are held in memory, so restarting the app signs teachers out.

## API Endpoints

| Method | Endpoint | Description |
| ------ | -------- | ----------- |
| GET | `/activities` | Get activities and participant lists |
| GET | `/auth/status` | Check whether the current visitor is signed in |
| POST | `/auth/login` | Sign in with a teacher username and password |
| POST | `/auth/logout` | Sign out |
| POST | `/activities/{activity_name}/signup?email=student@mergington.edu` | Register a student (teacher login required) |
| DELETE | `/activities/{activity_name}/unregister?email=student@mergington.edu` | Unregister a student (teacher login required) |

## Data Model

The application uses a simple data model with meaningful identifiers:

1. **Activities** - Uses activity name as identifier:

   - Description
   - Schedule
   - Maximum number of participants allowed
   - List of student emails who are signed up

2. **Students** - Uses email as identifier:
   - Name
   - Grade level

Activity registrations and teacher sessions are stored in memory and reset when the server restarts. Teacher password hashes are stored in the ignored local `src/teachers.json` file.
