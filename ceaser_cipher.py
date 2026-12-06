# CHANGED: commented out, it was broken (ord(mssg), append = [c]) and never used
# def getting_set_of_numbers(mssg):
#   numbers=[]
#   for char in mssg :
#     c=ord(mssg)-65
#     numbers.append = [c]
#   return numbers

ALPHABET = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz"   # ADDED: one ring


def encrypt(mssg , key):
    letters = []
    for i in mssg:
        if i in ALPHABET:                                  
            e = (ALPHABET.index(i) + key) % 52             
            letters.append(ALPHABET[e])                    
        elif '0' <= i <= '9':
            e = (ord(i) - 48 + key) % 10
            letters.append(chr(e + 48))
        else:
            letters.append(i)

    return letters


def decrypt(text, k):
    return encrypt(text, -1*k)


def ceaser_cypher(mssg , key , choice ): 
    while choice not in(1,2):
      choice = int(input("heyy , you wanna encrypt a text (1) or decrypt it (2) ?"))  

    if(choice==1):
        return "the encrypted mssg : " + "".join(encrypt(mssg , key))   # CHANGED: join was wrong
    elif (choice==2):
        return "the decrypted mssg : " + "".join(decrypt(mssg , key))   # CHANGED


print(ceaser_cypher("kawtherKK123" , 1 , 1))
