ALPHABET = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz"  


def vigenere(text, key, mode):
    """mode = 1 : chiffrer  |  mode = 2 : dechiffrer"""
    # key = key.upper()                      
    result = ""
    i = 0 
    for ch in text:
        if ch in ALPHABET:                  
            k = ALPHABET.index(key[i % len(key)])  
            if mode == 2:
                k = -k
            x = ALPHABET.index(ch)           
            result += ALPHABET[(x + k) % 52] 
            i += 1  
        elif '0' <= ch <= '9':               
            k = ALPHABET.index(key[i % len(key)])
            if mode == 2:
                k = -k
            result += str((int(ch) + k) % 10)
            i += 1       
        else:
            result += ch    
    return result


def vigenere_cypher():

    print("Hey, welcome to the Vigenere cipher")

    choice = 0
    while choice not in (1, 2):
        try:
            choice = int(input("\nDo you want to encrypt (1) or decrypt (2) a text? "))
        except ValueError:
            choice = 0

    # ask for the key until it contains only letters
    key = ""
    while key == "":
        key = input("\nEnter the key (letters only): ").strip()
        if not (key.isascii() and key.isalpha()):
            print("Invalid key: use letters only (A-Z), no spaces, digits or accents. Try again.")
            key = ""

    if choice == 1:
        mssg = input("\nEnter the message: ")
        print("Encrypted:", vigenere(mssg, key, 1))
    else:
        mssg = input("\nEnter the encrypted message: ")
        print("Decrypted:", vigenere(mssg, key, 2))


vigenere_cypher()

