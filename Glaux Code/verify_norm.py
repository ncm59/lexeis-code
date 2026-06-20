import re

orig = open('C:/Users/navee/Desktop/Glaux Code/Aristotle xmls/0086-001.xml', encoding='utf-8').read()
new  = open('C:/Users/navee/Desktop/Glaux Code/new xmls/0086-001.xml', encoding='utf-8').read()

m_orig = re.search(r'form="(\S+)"', orig)
m_new  = re.search(r'form="(\S+)"', new)

word_orig = m_orig.group(1)
word_new  = m_new.group(1)

import sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
print(f"Word: {word_orig!r}")
print(f"Original codepoints ({len(word_orig)} chars): {[hex(ord(c)) for c in word_orig]}")
print(f"New      codepoints ({len(word_new)} chars): {[hex(ord(c)) for c in word_new]}")
