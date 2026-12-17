from pymongo import MongoClient

class DBConnection:
    @staticmethod
    def get_connection():
        print("TRACE get_connection en db connection")
        connection = MongoClient(
            host="domotic-mongodb",
            port=27017
        )
        # for testing; remove after
       # print(connection.admin.command("ping"))
        return connection
