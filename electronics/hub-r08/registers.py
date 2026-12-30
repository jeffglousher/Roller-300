"""Refresh the host integration tables. PCB parts are counted only in the PCBA BOM."""
from design import *
records=table('components.csv')
a=[list(records[0])]
for r in records:
    if r['group']=='Lighting' or r['group']=='PCB' and not r['item'].startswith('R07'):continue
    if r['group']=='Interconnect' and r['item'].startswith(('GCT','Molex')):continue
    if r['item'].startswith('R07'):
        r.update(item='R08 assembled hub PCB',inventory='R08',note='52 parts including J1. Use bom.csv once per unit. If purchasing top assembly only, install one loose J1.')
    if r['item']=='Floor guide and opaque sleeve':r['note']='Diameter 6.4 mm x 26.65 mm. Verify 0.4 mm target board gap, isolation and diffusion'
    if r['item']=='Front diffuser':r['note']='Center Z177.1, 19 x 4.2 x 3.03 mm. Bench check coupling'
    if r['item']=='Printed guide rails':r['note']='Use R08 with relieved underside for emitters and pads'
    if r['item'].startswith('J5 or'):r['note']='Do not fit. SH3 pads and series resistance only. Condition externally and verify cable before use.'
    a.append(list(r.values()))
writecsv('components.csv',a)
records=table('interfaces.csv')
a=[list(records[0])]
for r in records:
    k=r['function']
    if k=='Thermal':r.update(configuration='GPIO16 enables U8, GPIO26 fault active low. J8.1 feeds U8 then U7. No J1 power tie. USB DP/DM pass directly to J7')
    if k in ('Front illumination','Floor illumination'):
        j=int(k=='Floor illumination')
        r.update(ownership=f'BCM{12+j} J1.{32+j} PWM{j}',connection=f'SYS_5V via one 220 ohm resistor per LED to '+['D1/D2 to Q1','D3-D6 to Q2'][j],configuration='Duty 0-100%, default off, 20 kHz starting point',release_check='Verify boot and reset off. Check thermal drift, flicker, glare and brightness with real guides.')
    if 'wheel option' in k:
        j=int('Right' in k)
        r.update(ownership=f'BCM{23+j} J1.{16+2*j}',connection=f'J{5+j} SH3 1 GND 2 Pi 3V3 3 signal via R{18+j} 1k',configuration='DNP connector and resistor',release_check='3.3 V only. Condition externally. Verify pin order, noise, pull-up, ESD and thresholds.')
    a.append(list(r.values()))
writecsv('interfaces.csv',a)
