"""Local linear checks using the KiCad-bundled ngspice shared library. No hardware access."""
import ctypes as c,os,json,math,sys
from pathlib import Path
root=Path(__file__).resolve().parent
os.chdir(root)
bin=Path(sys.argv[1])
with os.add_dll_directory(str(bin)):
    lib=c.CDLL(str(bin/'ngspice.dll'))
messages=[]
@c.CFUNCTYPE(c.c_int,c.c_char_p,c.c_int,c.c_void_p)
def log(msg,idx,data):
    messages.append(msg.decode(errors='replace'))
    return 0
@c.CFUNCTYPE(c.c_int,c.c_int,c.c_bool,c.c_bool,c.c_int,c.c_void_p)
def cleanup(*args):return 0
assert __debug__
assert not lib.ngSpice_Init(log,None,cleanup,None,None,None,None)
def cmd(s):assert not lib.ngSpice_Command(s.encode()),s
deck="""E04 RC screens. Ideal sources and idealized PG low. No semiconductor macromodels.
Varm fc 0 5.281265
R38 fc ramp 15k
R39 ramp 0 10k
C40 ramp 0 4.7u ic=0
R42 fc mon 47k
R40 mon 0 10k
R41 mon 0 9.1k
* Isolated sense compensation with a 1A step in indicated load
Ics 0 err pulse(0 75u 1m 1n 1n 19m 30m)
R26 err 0 1.3k
C50 err 0 33n ic=0
* 20pF illustrative Rev F cable disconnect, R29 + R30
Rrun held 0 12.2k
Cline held 0 20p ic=3.3
.end"""
lines=deck.splitlines()
arr=(c.c_char_p*(len(lines)+1))(*[l.encode() for l in lines],None)
assert not lib.ngSpice_Circ(arr)
cmd("tran 1n 2u uic")
cmd("meas tran edge trig v(held) val=2 fall=1 targ v(held) val=0.8 fall=1")
cmd("tran 0.5u 12m uic")
cmd("meas tran blank when v(ramp)=v(mon) rise=1")
cmd("meas tran settle when v(err)=0.06163176 rise=1")
values={}
for msg in messages:
    line=msg.replace("stdout ","").split()
    if len(line)>2 and line[0] in ['edge','blank','settle'] and line[1]=='=':values[line[0]]=float(line[2])
if len(values)!=3:print(messages[-22:]);raise RuntimeError('missing measurements')
print(values)
for key,target in [('blank',.007374),('settle',.0010429),('edge',12.2e3*20e-12*math.log(2/.8))]:
    assert abs(values[key]/target-1)<.005
result=dict(tests='Ideal RC networks only',full_circuit=False,Rev_F_disconnected_ns_per_V=values['edge']*1e9/1.2,
            Rev_G_nominal_PG_grounded_blank_ms=values['blank']*1e3,Rev_G_sense_tau_us=(values['settle']-.001)*1e6)
(root/'linear.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf8')

