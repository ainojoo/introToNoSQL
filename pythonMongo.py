from datetime import datetime

from pymongo import MongoClient

client = MongoClient("mongodb://localhost:27017/")
db = client["eventManager"]


print("This is your greatest event manager!")


def commands():
    print("What do you wanna do?")
    print("1. List all events")
    print("2. Create new event")
    print("3. Edit event")
    print("4. List all people")
    print("5. Add new person")
    print("6. Edit a person")
    print("7. Add participant to event")
    print("8. Delete event")
    print("9. Delete person")
    print("10. End")
    print()


def select_person():
    people = list(db.people.find())
    if not people:
        print("No people found.")
        return None
    for index, person in enumerate(people, start=1):
        print(f"{index}. {person['name']}")
    while True:
        try:
            choice = int(input("Select person: "))
            if 1 <= choice <= len(people):
                return people[choice - 1]
            print("Invalid selection.")
        except ValueError:
            print("Enter a number.")
    print()


def select_event():
    events = list(db.events.find())
    if not events:
        print("No events found.")
        return None
    for index, event in enumerate(events, start=1):
        print(f"{index}. {event['title']}")
    while True:
        try:
            choice = int(input("Select event: "))
            if 1 <= choice <= len(events):
                return events[choice - 1]
            print("Invalid selection.")
        except ValueError:
            print("Enter a number.")
    print()


def list_events():
    events = db.events.find()
    people = db.people.find()
    people_dict = {}
    for person in people:
        people_dict[person["_id"]] = person["name"]
    for event in events:
        print(event["title"])
        print(f"Description: {event['description']}")
        print(f"Starts: {event['startDate'].strftime('%Y-%m-%d')}")
        endDate = event.get("endDate")
        if endDate:
            print(f"Ends: {endDate.strftime('%Y-%m-%d')}")
        print(f"Organizer: {people_dict[event['organizer']]}")
        print("Participants:")
        for participant in event["participants"]:
            print(people_dict[participant])
        print()


def create_event():
    print("Provide info for new event")
    title = input("Title: ")
    desc = input("Description: ")
    while True:
        try:
            startDate = datetime.strptime(
                input("Start date (yyyy-mm-dd): "), "%Y-%m-%d"
            )
            break
        except ValueError:
            print("Invalid date format. Use yyyy-mm-dd.")
    while True:
        endDate = input("End date (yyyy-mm-dd), optional leave empty: ")
        if endDate == "":
            endDate = None
            break
        try:
            endDate = datetime.strptime(endDate, "%Y-%m-%d")
            break
        except ValueError:
            print("Invalid date format. Use yyyy-mm-dd.")
    print("Choose organizer: ")
    organizer = select_person()
    if organizer is None:
        return
    event = {
        "title": title,
        "description": desc,
        "startDate": startDate,
        "endDate": endDate,
        "organizer": organizer["_id"],
        "participants": [],
    }
    db.events.insert_one(event)
    print()


def edit_event():
    event = select_event()
    if event is None:
        return
    print(f"Current title: {event['title']}")
    print(f"Current description: {event['description']}")
    print()
    while True:
        print("What do you want to edit?")
        print("1. Title")
        print("2. Description")
        print("3. Organizer")
        print("4. Start date")
        print("5. End date")
        print("0. Return to menu")
        choice = input("Choice: ")
        print()
        if choice == "1":
            new_title = input("New title: ")
            db.events.update_one({"_id": event["_id"]}, {"$set": {"title": new_title}})
            event["title"] = new_title
        elif choice == "2":
            new_desc = input("New description: ")
            db.events.update_one(
                {"_id": event["_id"]}, {"$set": {"description": new_desc}}
            )
            event["description"] = new_desc
        elif choice == "3":
            print("Select new organizer: ")
            organizer = select_person()
            if organizer:
                db.events.update_one(
                    {"_id": event["_id"]}, {"$set": {"organizer": organizer["_id"]}}
                )
                event["organizer"] = organizer["_id"]
        elif choice == "4":
            while True:
                new_start = input("Updated start date (yyyy-mm-dd) : ")
                try:
                    new_start = datetime.strptime(new_start, "%Y-%m-%d")
                    break
                except ValueError:
                    print("Invalid date format. Use yyyy-mm-dd.")
            db.events.update_one({"_id": event["_id"]}, {"$set": {"startDate": new_start}})
            event["startDate"] = new_start
        
        elif choice == "5":
            while True:
                new_end = input("Updated end date (yyyy-mm-dd), leave empty to delete: ")
                if new_end=="":
                    new_end = None
                    break
                try:    
                    new_end = datetime.strptime(new_end, "%Y-%m-%d")
                    break
                except ValueError:
                    print("Invalid date format. Use yyyy-mm-dd.")
            db.events.update_one({"_id": event["_id"]}, {"$set": {"endDate": new_end}})
            event["endDate"] = new_end
        elif choice == "0":
            break
        else:
            print("Invalid choice.")
        print()


def delete_event():
    print("What you want to delete?")
    event = select_event()
    if event is None:
        return
    result = db.events.delete_one({"_id": event["_id"]})
    if result.deleted_count == 1:
        print("Delete successful")
    print()

def list_people():
    people = db.people.find()
    for person in people:
        print(person["name"])
        print(person["birthdate"].strftime("%Y-%m-%d"))
        print(person["phone"])
        print()


def add_person():
    print("Provide persons info")
    name = input("Name: ")
    while True:
        try:
            birthdate = datetime.strptime(input("Birthdate (yyyy-mm-dd): "), "%Y-%m-%d")
            break
        except ValueError:
            print("Invalid date format. Use yyyy-mm-dd.")
    phone = input("Phone: ")
    person = {"name": name, "birthdate": birthdate, "phone": phone}
    db.people.insert_one(person)
    print()

def edit_person():
    person = select_person()
    if person is None:
        return
    print(f"Current name: {person['name']}")
    print(f"Current birthdate: {person['birthdate'].strftime('%Y-%m-%d')}")
    print(f"Current phone: {person['phone']}")
    while True:
        print("What do you want to edit?")
        print("1. Name")
        print("2. Birthdate")
        print("3. Phone")
        print("0. Return to menu")
        choice = input("Choice: ")
        if choice == "1":
            new_name = input("New name: ")
            db.people.update_one({"_id": person["_id"]}, {"$set": {"name": new_name}})
            person["name"] = new_name
        elif choice == "2":
            while True:
                try:
                    new_birthdate = datetime.strptime(
                        input("New birthdate (yyyy-mm-dd): "), "%Y-%m-%d"
                    )
                    break
                except ValueError:
                    print("Invalid date format. Use yyyy-mm-dd.")
            db.people.update_one(
                {"_id": person["_id"]}, {"$set": {"birthdate": new_birthdate}}
            )
            person["birthdate"] = new_birthdate
        elif choice == "3":
            new_phone = input("New phone: ")
            db.people.update_one({"_id": person["_id"]}, {"$set": {"phone": new_phone}})
            person["phone"] = new_phone
        elif choice == "0":
            break
        else:
            print("Invalid choice.")
    print()

def delete_person():
    print("Who do you want to delete?")
    person = select_person()
    if person is None:
        return
    organizer_event = db.events.find_one({"organizer": person["_id"]})
    if organizer_event:
        print(
            f"Cannot delete {person['name']}. "
            "Person is organizer of one or more events."
        )
        return
    db.events.update_many(
        {"participants": person["_id"]}, {"$pull": {"participants": person["_id"]}}
    )
    result = db.people.delete_one({"_id": person["_id"]})
    if result.deleted_count == 1:
        print("Delete successful")
    else:
        print("Nothing found to delete")
    print()


def add_participation():
    print("Which event you want add a participant to?")
    event = select_event()
    if event is None:
        return
    print("Choose participant to add")
    person = select_person()
    if person is None:
        return
    db.events.update_one({"_id": event["_id"]}, {"$addToSet": {"participants": person["_id"]}})
    print()

while True:
    commands()
    command = input("Type in the command number:")
    print()

    if command == "1":
        list_events()
    elif command == "2":
        create_event()
    elif command == "3":
        edit_event()
    elif command == "4":
        list_people()
    elif command == "5":
        add_person()
    elif command == "6":
        edit_person()
    elif command == "7":
        add_participation()
    elif command == "8":
        delete_event()
    elif command == "9":
        delete_person()
    elif command == "10":
        break
    else:
        print("I don't know that command")

print("Goodbye!")
