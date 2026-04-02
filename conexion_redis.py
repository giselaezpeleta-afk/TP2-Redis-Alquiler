from flask import Flask, jsonify, request, render_template
import redis

# conexion a redis
r = redis. Redis (
    host='127.0.0.1',
    port = 6379,
    db=0,
    decode_responses = True #importante oara q se uelva string
)

app = Flask(__name__)

#test d econexion
@app.route ('/')
def inicio():
    return render_template('index.html')

@app.route ('/cargar')
def cargar_capitulos():
    capitulos = [
       (1, "El mandaloriano", 1),
        (2, "El niño", 1),
        (3, "El pecado", 1),
        (4, "Santuario", 1),
        (5, "El pistolero", 1),
        (6, "El prisionero", 1),
        (7, "El ajuste de cuantas", 1),            
        (8, "Redencion", 1),    

        (9, "El mariscal", 2),
        (10, "La pasajera", 2),
        (11, "La heredera", 2),
        (12, "El asedio", 2),
        (13, "La jedi", 2),
        (14, "La tragedia", 2),
        (15, "El creyente", 2),            
        (16, "El rescate", 2),    

        (17, "El apostata", 3),
        (18, "Las minas de Mandalore", 3),
        (19, "El converso", 3),
        (20, "El huerfano", 3),
        (21, "El pirata", 3),
        (22, "Pistoleros a sueldo", 3),
        (23, "Los espias", 3),            
        (24, "El regreso", 3),    
    ]
    for id, titulo, temporada in capitulos:
        r.hset(f"capitulo:{id}", mapping={
            "titulo": titulo,
            "temporada": temporada,
            "estado":"disponible"
        })
    return "Capitulos cargados"   

@app.route ('/capitulos')
def listar_capitulos():
    lista=[]
    for i in range (1,25):
        key=f"capitulo:{i}"
        data=r.hgetall(key)

        if data:

            #verifico q la reserva sigue viva
            reserva=r.exists(f"reserva:{i}")

            if data ["estado"] == "reservado" and not reserva:
                #expiro, vuelvo a disponible
                r.hset(key, "estado", "disponible")
                data["estado"]="disponible"

            cap={
                "id": i,
                "titulo":data.get("titulo"),
                "temporada":data.get("temporada"),
                "estado":data.get("estado"),
            }
            lista.append(cap)
    return jsonify(lista)

@app.route ('/alquilar/<int:id>', methods=['POST'])
def alquilar (id):
    key=f"capitulo:{id}"
    data=r.hgetall(key)
    
    if not data:
        return jsonify({"ERROR" : "No existe el capitulo"})
    
    if data["estado"] != "disponible" :
        return jsonify({"ERROR" : "No disponible"})
    
    #cambiar a estado reservado
    r.hset(key, "estado", "reservado")
    #cable temporal para la reserva(1min=60seg)
    r.setex(f"reserva:{id}", 60, "activa")
    return jsonify({"mensaje" : "Capitulo reservado por 4 min."})


@app.route ('/confirmar/<int:id>/<int:precio>')
def confirmar(id, precio):

    key = f"capitulo:{id}"
    data = r.hgetall(key)

    if not data:
        return jsonify({"ERROR" : "No existe"})
    
    if data["estado"] != "reservado" :
        return jsonify({"ERROR" : "No esta reservado"})
    
    #cambiar a estado alquilado
    r.hset(key, "estado", "alquilado")
    #guardar alquiler por 24hs 86400 seg
    r.setex(f"alquiler:{id}", 86400, precio)
    return jsonify({"mensaje" : "Alquiler confirmado por 24hs."})

if __name__=='__main__':
    app.run(debug=True)

    