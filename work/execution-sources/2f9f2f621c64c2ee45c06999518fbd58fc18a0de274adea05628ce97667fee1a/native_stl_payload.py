"""Compare payloads from native STL writers without altering any mesh.

The CAD application supplies geometry. This module only decodes two STL
serializations and compares their ordered float32 vertex records.
"""
import hashlib,struct

def payload(data):
    if len(data)>=84 and len(data)==84+50*struct.unpack_from('<I',data,80)[0]:
        triangles=[];normals=[]
        for offset in range(84,len(data),50):
            x=struct.unpack_from('<12fH',data,offset)
            normals.append(x[:3]);triangles.append(x[3:12])
        encoding='binary'
    else:
        vertices=[];normals=[]
        for line in data.decode('ascii').splitlines():
            words=line.split()
            if words[:1]==['vertex']:
                assert len(words)==4;vertices.extend(float(x) for x in words[1:])
            elif words[:2]==['facet','normal']:
                assert len(words)==5;normals.append(tuple(float(x) for x in words[2:]))
        assert len(vertices)==9*len(normals) and normals
        triangles=[vertices[i:i+9] for i in range(0,len(vertices),9)];encoding='ASCII'
    # STL's binary coordinates are float32. Ignore the sign bit of zero only.
    vertex_bytes=b''.join(struct.pack('<9f',*[0.0 if x==0 else x for x in t]) for t in triangles)
    return dict(encoding=encoding,triangle_count=len(triangles),vertex_bytes=vertex_bytes,normals=normals)

def compare(current,retained):
    a=payload(current);b=payload(retained)
    equal=a['vertex_bytes']==b['vertex_bytes']
    return dict(current_encoding=a['encoding'],retained_encoding=b['encoding'],
        current_triangle_count=a['triangle_count'],retained_triangle_count=b['triangle_count'],
        ordered_float32_vertices_match=equal,signed_zero_normalized=True,
        ordered_vertex_payload_sha256=hashlib.sha256(a['vertex_bytes']).hexdigest(),
        retained_vertex_payload_sha256=hashlib.sha256(b['vertex_bytes']).hexdigest(),
        facet_normals_match=a['normals']==b['normals'],whole_export_bytes_match=current==retained)
