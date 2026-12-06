import random

ALPHABET = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz"   # ADDED: one ring of 52


def otp_encrypt(message):
    # random key: one letter of the ring per letter of the message
    key = "".join(random.choice(ALPHABET) for ch in message if ch in ALPHABET)

    result = ""
    i = 0
    for ch in message:
        if ch in ALPHABET:
            k = ALPHABET.index(key[i])                 # shift = key letter position
            result += ALPHABET[(ALPHABET.index(ch) + k) % 52]
            i += 1
        else:
            result += ch                               # digits, spaces, symbols unchanged
    return result, key


def otp_decrypt(message, key):
    if len(key) != sum(ch in ALPHABET for ch in message):
        return None                                    # wrong key length

    result = ""
    i = 0
    for ch in message:
        if ch in ALPHABET:
            k = ALPHABET.index(key[i])
            result += ALPHABET[(ALPHABET.index(ch) - k) % 52]
            i += 1
        else:
            result += ch
    return result


def otp_cipher():
    choice = 0
    while choice not in (1, 2):
        try:
            choice = int(input("Encrypt (1) or decrypt (2)? "))
        except ValueError:
            choice = 0

    if choice == 1:
        message = input("Enter your message: ")
        encrypted, key = otp_encrypt(message)
        print("Encrypted:", encrypted)
        print("Key:", key)
    else:
        message = input("Enter encrypted text: ")
        key = input("Enter key: ")                     # CHANGED: no .upper(), key is case-sensitive
        if any(c not in ALPHABET for c in key):
            print("Invalid key: letters only!")
            return
        result = otp_decrypt(message, key)
        if result is None:
            print("Invalid key length!")
        else:
            print("Decrypted:", result)


otp_cipher()