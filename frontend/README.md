# Task Management SaaS Frontend

A responsive dashboard prototype for the Task Management SaaS Platform.

## Preview locally

Open `index.html` in a browser, or run a local static server:

```bash
python3 -m http.server 8080
```

Then visit `http://localhost:8080`.

## Included interactions

- Task filtering and search
- Create and edit task modal
- Toggle task completion
- Responsive desktop and mobile layouts

## Backend integration

The prototype currently uses sample task data so the UI can be reviewed without a running backend. `app.js` defines the API Gateway base URL as `http://localhost:5005`. Wire the login and task API calls to the existing API Gateway endpoints before treating this as a production-connected frontend.

## Screenshots

![TaskFlow dashboard](screenshots/dashboard.png)

![Create task dialog](screenshots/create-task.png)

![TaskFlow sign-in screen](screenshots/login.png)

These are static UI preview captures for project documentation. The dashboard currently uses sample data; API authentication and live task persistence are the next integration step.

## Screenshots

![TaskFlow dashboard](screenshots/dashboard.png)

![TaskFlow sign-in screen](screenshots/login.png)

These are static UI preview captures for project documentation. The dashboard currently uses sample data; API authentication and live task persistence are the next integration step.
