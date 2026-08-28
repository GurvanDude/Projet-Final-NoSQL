const appDatabase = process.env.MONGO_DB
const appUsername = process.env.MONGO_APP_USERNAME
const appPassword = process.env.MONGO_APP_PASSWORD

const appDb = db.getSiblingDB(appDatabase)

appDb.createUser({
  user: appUsername,
  pwd: appPassword,
  roles: [
    {
      role: "readWrite",
      db: appDatabase
    }
  ]
})
