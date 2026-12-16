import socket, struct, subprocess, sys, time, os, signal, re

def rcon(sock, kind, text):
    data = struct.pack('<ii', 1, kind) + text.encode() + b'\0\0'
    sock.sendall(struct.pack('<i', len(data)) + data)
    size = struct.unpack('<i', sock.recv(4))[0]
    body = b''
    while len(body) < size:
        body += sock.recv(size - len(body))
    return body[8:-2].decode('utf-8', 'replace')

os.makedirs('run', exist_ok=True)
open('run/eula.txt', 'w').write('eula=true\n')
open('run/server.properties', 'w').write('enable-rcon=true\nrcon.password=ci\nrcon.port=25575\nonline-mode=false\n')
log = open('server.log', 'w')
server = subprocess.Popen(['./gradlew', 'runServer', '--no-daemon'], stdout=log, stderr=subprocess.STDOUT, start_new_session=True)

def fail(reason):
    os.killpg(server.pid, signal.SIGKILL)
    print(open('server.log').read()[-20000:])
    sys.exit(reason)

for _ in range(600):
    time.sleep(2)
    if 'RCON running' in open('server.log').read():
        break
    if server.poll() is not None:
        fail('server exited during start')
else:
    fail('server did not start')

s = socket.create_connection(('127.0.0.1', 25575), timeout=300)
rcon(s, 3, 'ci')
PLANETS = ['kharr', 'helda', 'tarr', 'silvana', 'vorun', 'ossa', 'nerea']
MOBS = ['ork', 'frost_walker', 'rust_automaton', 'spore_hunter', 'ash_born', 'bone_raider', 'tide_stalker']
problems = []
for planet in PLANETS:
    print(planet, rcon(s, 2, f'execute in hammercraft:{planet} run forceload add -96 -96 96 96'))
    time.sleep(20)
    for mob in MOBS:
        rcon(s, 2, f'execute in hammercraft:{planet} run summon hammercraft:{mob} 0 150 0')
    out = rcon(s, 2, f'execute in hammercraft:{planet} if block 0 -64 0 minecraft:bedrock')
    print(planet, 'bedrock check:', out)
    if 'passed' not in out.lower():
        fail(planet + ' was not generated')
    for kind in ['plains', 'forest', 'mountains', 'river', 'ocean']:
        res = rcon(s, 2, f'execute in hammercraft:{planet} run locate biome hammercraft:{planet}_{kind}')
        print(planet, kind, '->', res)
        if 'nearest' not in res.lower() and 'ближайш' not in res.lower():
            problems.append(f'{planet}_{kind}: {res}')
print('BIOME PROBLEMS:', problems)
rcon(s, 2, 'stop')
server.wait(timeout=300)
text = open('server.log').read()
bad = [l for l in text.splitlines() if re.search(r'/(ERROR|FATAL)\]|Exception', l) and re.search('hammercraft|worldgen|feature|loot|recipe|registr', l, re.I)]
print('\n'.join(bad[:60]))
if bad:
    sys.exit('errors in server log')
if problems:
    sys.exit('some biomes cannot be found: ' + '; '.join(problems))
print('smoke test passed')
