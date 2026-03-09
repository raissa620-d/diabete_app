import os
import argparse

def corrompre_fichier(fichier):
    # Sauvegarde originale
    if os.path.exists(fichier):
        with open(fichier, 'rb') as f:
            data = f.read()
        with open(fichier + '.bak', 'wb') as f:
            f.write(data)
        
        # Corruption (XOR simple)
        with open(fichier, 'rb') as f:
            data = bytearray(f.read())
        for i in range(len(data)):
            data[i] ^= 0xFF  # XOR avec 0xFF
        with open(fichier, 'wb') as f:
            f.write(data)
        print(f"[+] Fichier corrompu : {fichier}")
    else:
        print("[-] Fichier introuvable.")

def restaurer_fichier(fichier):
    # Restauration depuis sauvegarde
    if os.path.exists(fichier + '.bak'):
        with open(fichier + '.bak', 'rb') as f:
            data = f.read()
        with open(fichier, 'wb') as f:
            f.write(data)
        print(f"[+] Fichier restauré : {fichier}")
    else:
        print("[-] Pas de sauvegarde trouvée.")


parser = argparse.ArgumentParser(description="Corruption/restauration de fichier.")
parser.add_argument('fichier', help='Fichier cible')
parser.add_argument('--restore', action='store_true', help='Restaurer le fichier')
args = parser.parse_args()

if args.restore:
    restaurer_fichier(args.fichier)
else:
    corrompre_fichier(args.fichier)
