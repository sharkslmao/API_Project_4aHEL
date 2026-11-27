import requests 

url_breeds_list = "https://dog.ceo/api/breeds/list/all"
list_data = requests.get(url_breeds_list)
list_data = list_data.json()



dictionary = list_data["message"] #alle breeds und subbreeds 

#Benutzer Abfrage welche Rasse
breed = input("What dog breed would you like to see?").strip().lower() 
#strip verhindert dass leerzeichen zu fehlern führen, lower wandelt großbuchstaben in kleine um


dictionary_breed = sorted(dictionary.keys())

#prüfen ob die angegebene rasse im dictionary verfügbar ist
if (breed in dictionary):

    question_sub_breed = input("""Would you like to add a sub-breed? For example: sub-breed: yorkshire breed: terrier"
If not just type 'no' , if yes please enter the sub-breed or just type 'yes' to get a list of the availible sub-breeds. """).strip().lower() 

    if (question_sub_breed == "no"):
        #anzahl der bilder abfragen
        amount =  int(input("How many pictures would you like to get?"))
        url_no_sub = f"https://dog.ceo/api/breed/{breed}/images/random/{amount}"
        data_no_sub = requests.get(url_no_sub)
        data_no_sub = data_no_sub.json() 
        print(data_no_sub) 

    elif (question_sub_breed == "yes"):
        if dictionary[breed]: #überprüft ob ein value(sub breed) eintrag zum key(breed) vorhanden ist
            answer = input("Would you like to see the list of sub-breeds for your dog type? ").strip().lower()
            if (answer == "yes"):
                print(dictionary[breed])#nur die unterklassen der eingegebenen Rasse werden angezeigt
            
            else:
                print("byebye")   
        else: 
            print("""This breed has no sub-breed, sorry :( ...get some pictures of the main breed instead :)""")
            url_no_sub = f"https://dog.ceo/api/breed/{breed}/images/random/3"
            data_no_sub = requests.get(url_no_sub)
            data_no_sub = data_no_sub.json() 
            print(data_no_sub)    

    else:
        sub_breed = question_sub_breed

        if(sub_breed in dictionary[breed]):#nur die unterklassen der eingegebenen rasse werden angezeigt
             #anzahl der bilder abfragen
             amount =  int(input("How many pictures would you like to get? Please answer with a number, e.g. 3"))
             #Url der API
             url = f"https://dog.ceo/api/breed/{breed}/{sub_breed}/images/random/{amount}" 
             data = requests.get(url)
             data = data.json()   
             #Daten anzeigen(als links)
             print(data)

        else:
            print("Entered sub-breed not availiable.")
            if dictionary[breed]: #überprüft ob ein value(sub breed) eintrag zum key(breed) vorhanden ist
                answer = input("Would you like to see the list of sub-breeds for your dog type? ").strip().lower()

                if (answer == "yes"):
                    print(dictionary[breed])#nur die unterklassen der eingegebenen Rasse werden angezeigt
            
                else:
                    print("byebye")
            else: 
                print("""This breed has no sub-breed, sorry :( ...get some pictures of the main breed instead :)""")
                url_no_sub = f"https://dog.ceo/api/breed/{breed}/images/random/3"
                data_no_sub = requests.get(url_no_sub)
                data_no_sub = data_no_sub.json() 
                print(data_no_sub) 
else:
    print("Entered breed is not availible. Please enter a breed or take a look at the breed list :)")
    question_breed = input("Would you like to view the breed list? Answer with 'yes' or 'no' ").lower().strip()

    if(question_breed == "yes"):
        print(dictionary_breed)

    else:
        print("Byebye")

