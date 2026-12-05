# Environment setup

Copy `.env.example` to `.env` in the repository root.

For Docker Compose, `MONGO_URI` is overridden for the backend to use the internal `mongo` service. For running Flask directly on Windows, change it to `mongodb://localhost:27017/vandhan_connect`.

Generate strong random `SECRET_KEY` and `JWT_SECRET_KEY` values before any shared deployment. Never commit `.env`.

For MongoDB Atlas, create a database user with least privilege, allow only appropriate network access, and put the connection string into the hosting secret configuration. Do not publish it in source code or chat.
