import re, sys
p = sys.argv[1]; s = open(p).read()
s = s.replace("repositories {", 'repositories {\n    maven { url = "https://dl.cloudsmith.io/public/geckolib3/geckolib/maven/" }', 1)
s, n = re.subn(r'(\n([ \t]*)minecraft\s+"net\.minecraftforge:forge:[^\n]*)', r'\1\n\2implementation fg.deobf("software.bernie.geckolib:geckolib-forge-1.20.1:4.4.9")', s, count=1)
assert n == 1, "forge dependency line not found"
open(p, "w").write(s)
