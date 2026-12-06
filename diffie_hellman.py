from help_functions import is_prime
import random
from math import gcd
from PIL import Image , UnidentifiedImageError
import json
import os
import hashlib      # ADDED (DH): turns the shared secret into a mask

"""
we apply first dh algorithme : 
1- choose generator g 
2- choose prime 
3- sender choose number a , reciever b 
4- calculate A = generator ^a mod prime 
5- calculate B = generator ^b mode prime 
6- sender sent A to reciever , and reviver sends B to sender 
7- calculate privit k = A^b mod mod prim = B^a mod prime
8- using this k we going to encrypt the privit key while new_d = old_d xor dh_generated_key , and n = p*q 
steps : 
encryption
1- choose 2 primes p and q
2- comute n = p*q
3- compute euler = (p-1)(q-1)
4- choose e randomly while 1<e<euler and e is a prime number
5- privite key (n , e )
6- encrypted mssg n^e mod n

decryption
1- d= e^-1 mod euler
2- decrypted_mssg = encrypted_mssg ^ d mod n

"""


def diffie_hellman(g, prime, a_sender, b_receiver):
    if not is_prime(prime) or not 1 < g < prime:
        return None
    if not (1 < a_sender < prime - 1 and 1 < b_receiver < prime - 1):
        return None
    A = pow(g, a_sender, prime)              # sender's public value
    B = pow(g, b_receiver, prime)            # receiver's public value
    K_sender = pow(B, a_sender, prime)
    K_receiver = pow(A, b_receiver, prime)   # same value as K_sender
    return K_sender


# ADDED (DH): asks the DH questions until they are valid
def ask_dh():
    while True:
        try:
            g = int(input("DH generator g: "))
            prime = int(input("DH prime: "))
            a = int(input("Sender private number: "))
            b = int(input("Receiver private number: "))
        except ValueError:
            print("Numbers only, try again.")
            continue
        K = diffie_hellman(g, prime, a, b)
        if K is not None:
            return K
        print("Invalid values: prime must be prime, 1 < g < prime, 1 < private < prime-1")


# CHANGED: protects d with K, weak, educational only (n is not used here)
def crypt_key(d, K, n):
    # mask = hashlib.shake_256(str(K).encode()).digest((n.bit_length() + 7) // 8)
    # return d ^ int.from_bytes(mask, "big")
    return d ^ K              # CHANGED: XOR d with the DH secret K (same function encrypts and decrypts)


def generate_keys(p, q):
    if not is_prime(p) or not is_prime(q) or p == q:
        return None
    n = p * q
    if n <= 62:                       # CHANGED: was 36, codes go up to 62
        return None
    euler = (p - 1) * (q - 1)

    e = random.randrange(2, euler)
    while gcd(e, euler) != 1:
        e = random.randrange(2, euler)
    d = pow(e, -1, euler)

    return (e, n), (d, n) 



def encryption(mssg, p, q):
    keys = generate_keys(p, q)
    if keys is None:                     # invalid primes or n too small
        print("Invalid keys: p and q must be different primes with p*q > 62")      # CHANGED
        return None
    public, private = keys
    e, n = public

    letters = []
    for i in mssg:
        if 'A' <= i <= 'Z':
            k = ord(i) - 64             
        elif 'a' <= i <= 'z':
            k = ord(i) - 97+27
        elif '0' <= i <= '9':
            k = ord(i) - 48 + 53         
        else:
            continue
        letters.append(k)

    c = []
    for k in letters:
        c.append(pow(k, e, n))           # c = k^e mod n

    return c, public, private             # cipher public , private


def decryption(mssg, private_key):
    d, n = private_key
    result = ""
    for x in mssg:
        k = pow(x, d, n)
        if k <= 26:
            result += chr(k + 64)            # uppercase
        elif k <= 52:
            result += chr(k - 27 + 97)       # lowercase
        else:
            result += chr(k - 53 + 48)       # digit
    return result
    


# c, public, private = encryption("HELLO7", 101, 113)
# print(c, public, private)
# print(decryption(c, private))            # HELLO7

def encrypt_image(path, p, q):

    
    keys = generate_keys(p, q)

    if keys is None or keys[0][1] <= 255:   #  pixels need n > 255
        print("Invalid keys")
        return None

    public, private = keys
    e, n = public

    
    img = Image.open(path).convert("RGB")


    cipher = []

    for pixel in img.getdata():
        for value in pixel:
            encrypted = pow(value, e, n)
            cipher.append(encrypted)

    # Create encrypted preview
    preview = Image.new("RGB", img.size)
    pixels = []

    for i in range(0, len(cipher), 3):
        r = cipher[i] % 256
        g = cipher[i + 1] % 256
        b = cipher[i + 2] % 256

        pixels.append((r, g, b))

    preview.putdata(pixels)
    preview.save("encrypted_preview.png")

    return cipher, img.size, private

# result = encrypt_image("photo.png", 17, 19)   # CHANGED: it ran on every load

def decrypt_image(cipher, size, private_key):
    d, n = private_key

    values = []
    for c in cipher:
        values.append(pow(c, d, n))     # m = c^d mod n

    pixels = []
    for i in range(0, len(values), 3):  # group back into (R, G, B)
        pixels.append((values[i], values[i + 1], values[i + 2]))

    img = Image.new("RGB", size)
    img.putdata(pixels)
    return img




def rsa_cipher():

    print("Hey, welcome to RSA")

    # 1) what do we work on?
    kind = 0
    while kind not in (1, 2):
        try:
            kind = int(input("\nWork on a message (1) or a picture (2)? "))
        except ValueError:
            kind = 0

    # 2) encrypt or decrypt?
    choice = 0
    while choice not in (1, 2):
        try:
            choice = int(input("Do you want to encrypt (1) or decrypt (2)? "))
        except ValueError:
            choice = 0

    # ---------------- MESSAGE ----------------
    if kind == 1:
        if choice == 1:
            K = ask_dh()                                  # ADDED (DH)
            mssg = input("\nEnter the message: ")

            result = None
            while result is None:
                try:
                    p = int(input("Enter a prime p: "))
                    q = int(input("Enter a prime q: "))
                except ValueError:
                    print("Numbers only, try again.")
                    continue
                result = encryption(mssg, p, q)

            cipher, public, private = result
            print("\nEncrypted:", *cipher)
            print("Public key  (e, n):", public)
            # print("Private key (d, n):", private, "(keep it, you need it to decrypt)")   # CHANGED: never show d
            d, n = private                                # ADDED (DH)
            print("Encrypted private key:", crypt_key(d, K, n))   # ADDED (DH)
            print("n:", n)                                # ADDED (DH)

        else:
            K = ask_dh()                                  # ADDED (DH)
            while True:
                try:
                    cipher = [int(x) for x in input("\nEnter the encrypted numbers (separated by spaces): ").split()]
                    enc_d = int(input("Enter the encrypted private key: "))   # CHANGED (DH)
                    n = int(input("Enter n: "))
                    d = crypt_key(enc_d, K, n)            # ADDED (DH): recover d
                    break
                except (ValueError, OverflowError):
                    print("Invalid input, try again.")

            try:                                          # ADDED: wrong DH values
                print("Decrypted:", decryption(cipher, (d, n)))
            except (ValueError, OverflowError):
                print("Decryption failed: wrong DH values or data")

    # ---------------- PICTURE ----------------
    else:
        if choice == 1:
            path = input("\nEnter the picture path: ")
            while True:
              try:
               Image.open(path).verify()      # checks it's a valid image
               break
              except (FileNotFoundError, UnidentifiedImageError, OSError):
                    path = input("Not a valid picture, try again: ")

               
            K = ask_dh()                                  # ADDED (DH)
            result = None
              
            while result is None:
                try:
                    p = int(input("Enter a prime p: "))
                    q = int(input("Enter a prime q: "))
                except ValueError:
                    print("Numbers only, try again.")
                    continue
                result = encrypt_image(path, p, q)

            cipher, size, private = result

            d, n = private                                # ADDED (DH)
            # save the cipher so we can decrypt later
            with open("encrypted_image.json", "w") as f:
                json.dump({"cipher": cipher, "size": list(size),
                           "n": n}, f)   # CHANGED: encrypted key is no longer saved in the file

            print("\nEncrypted data saved in: encrypted_image.json")
            print("Preview saved in: encrypted_preview.png")
            print("Encrypted private key:", crypt_key(d, K, n))   # ADDED: shown in terminal
            # print("Private key (d, n):", private, "(keep it, you need it to decrypt)")   # CHANGED (DH): saved encrypted in the file

        else:
            path = input("\nEnter the encrypted file (e.g. encrypted_image.json): ")
            while not os.path.isfile(path):
                path = input("File not found, try again: ")

            K = ask_dh()                                  # CHANGED (DH): replaces asking d and n

            while True:                                   # ADDED: type the key from the terminal
                try:
                    enc_d = int(input("Enter the encrypted private key: "))
                    break
                except ValueError:
                    print("Numbers only, try again.")

            with open(path) as f:
                data = json.load(f)

            try:                                          # ADDED: wrong DH values
                n = data["n"]
                d = crypt_key(enc_d, K, n)                # CHANGED: uses the typed key
                img = decrypt_image(data["cipher"], tuple(data["size"]), (d, n))
                img.save("decrypted.png")
                print("Decrypted picture saved in: decrypted.png")
            except (KeyError, ValueError, OverflowError):
                print("Decryption failed: wrong DH values or file")


if __name__ == "__main__":   # CHANGED: run the menu
    rsa_cipher()



"""
values for testing : 
g = 5 , prime = 23 , sender p_number = 6 , receiver p_number = 15
p = 101 , q = 103


"""