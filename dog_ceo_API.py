import requests 

url_breeds_list = "https://dog.ceo/api/breeds/list/all"
list_data = requests.get(url_breeds_list)
list_data = list_data.json()
#alle breeds und subbreeds 
dictionary = list_data["message"] 

dict_breeds = dictionary.keys() #nur die keys (in diesem fall alle breeds ohne die sub-breeds) keys = breeds
#print(dict_breeds)

dict_sub_breeds = dictionary.values()  #nur die values (in diesem fall alle sub-breeds) values = sub-breeds
#print(dict_sub_breeds)

#Benutzer Abfrage welche Rasse 
breed = input("Welche Hundeart möchtest du sehen?")

if breed in dictionary:
    print("yes")
    #sub_breed = input("Hat der Hund eine Unterklasse? z.B: australian shepherd ")

    #if sub_breed 
       # search = dictionary.get(breed)



#amount =  int(input("Wie viele Bilder hättest du gerne?"))

#URL der API 
#url = f"https://dog.ceo/api/breed/{breed}/{sub_breed}/images/random/{amount}"

#data = requests.get(url)
#data = data.json()   

#Daten anzeigen(als links)
#print(data)
