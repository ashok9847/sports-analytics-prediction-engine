import os
with open('sports_predictor.py', 'r', encoding='utf-8') as f:
    code = f.read()
code = code.replace(".png'))", ".png')")
with open('sports_predictor.py', 'w', encoding='utf-8') as f:
    f.write(code)
print("Fixed parentheses")
