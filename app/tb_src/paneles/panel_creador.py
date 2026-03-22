import dill
from ..main_classes import *


def borrar_db(m, scrapper: scrapping, bot_id=False):
    if m.text == "❌ Cancela!":
        scrapper.bot.send_message(m.chat.id, "Operación Cancelada", reply_markup=ReplyKeyboardRemove())
        return
    
    if m.text.startswith("✅ Si"):  
        if bot_id:
            #quiere eliminar la BD de un bot específico
            bots_iterar = scrapper.collection.find({"tipo": "telegram_bot", "telegram_id": bot_id}).to_list()

            for e, datos_db in enumerate(bots_iterar):
                scrapper_copia = dill.loads(datos_db["cookies"])["scrapper"]

                # if scrapper_copia.cola["uso"] and scrapper_copia.temp_dict:
                #   scrapper_copia.interrupcion = True

                scrapper_copia.administrar_BD(local=False)

            bots_iterar = scrapper.collection.find({"tipo": "telegram_bot", "telegram_id": bot_id}).to_list()

            scrapper.creador_dict = {"del_db": scrapper.collection.find_one({"tipo": "datos"})["creador_dict"]["del_db"] + [bot_id]}

        else:
            #Quiere eliminar las BD de TODOS los bots

            bots_iterar = scrapper.collection.find({"tipo": "telegram_bot"}).to_list()

            for e, datos_db in enumerate(bots_iterar):
                scrapper_copia = dill.loads(datos_db["cookies"])["scrapper"]

                # if scrapper_copia.cola["uso"] and scrapper_copia.temp_dict:
                    # scrapper_copia.interrupcion = True

                scrapper_copia.administrar_BD(local=False)

            bots_iterar = scrapper.collection.find({"tipo": "telegram_bot"}).to_list()

            scrapper.creador_dict = {"del_db": [datos["telegram_id"] for datos in scrapper.collection.find({"tipo": "telegram_bot"}).to_list()]}


        for e, datos_db in enumerate(bots_iterar):
            
            scrapper_copia = dill.loads(datos_db["cookies"])["scrapper"]

            scrapper_copia.bot.send_message(scrapper_copia._admin, """
<b>‼ADVERTENCIA‼</b>
Mi creador @{} ha hecho cambios en mi código fuente, borraré todos los datos de los clientes y algunos otros a excepción de los que te permiten administrarme.

Por ahora mantendré los datos hasta el próximo reinicio (el cual será pronto), luego del reinicio los usuarios perderán los planes y deberán volver a ingresar todo nuevamente (la información de publicaciones y sus cuentas en Facebook)

Sentimos las molestias, <b>este bot aún está en desarrollo</b>... Es normal que estos cambios pasen

A continación te enviaré los datos de tus clientes para que puedas reembolsarlos o renovarles el servicio 👇""".format(scrapper_copia.bot.get_chat(scrapper_copia.creador).username).strip())
            

            texto = "<b>Información de los usuarios</b>:\n\n"

            if scrapper_copia.entrada.usuarios:
                for e, usuario in enumerate(scrapper_copia.entrada.usuarios, 1):

                    if isinstance(usuario.plan, Administrador):
                        e -= 1
                        continue

                    if scrapper_copia.entrada.get_caducidad(usuario.telegram_id, scrapper_copia, True):
                        e -= 1
                        continue

                    texto_agregar = "{} => ID: <code>{}</code> , username: <b>{}</b> , plan: <b>{}</b> , Tiempo de Expiración: <b>{}</b>\n\n".format(e, usuario.telegram_id, "@" + scrapper_copia.bot.get_chat(usuario.telegram_id).username if scrapper_copia.bot.get_chat(usuario.telegram_id).username else str("No tiene"), usuario.plan.__class__.__name__, str(scrapper_copia.entrada.get_caducidad(usuario.telegram_id, scrapper_copia)) if scrapper_copia.entrada.get_caducidad(usuario.telegram_id, scrapper_copia) else "No tiene expiración")
                    
                    if not scrapper_copia.entrada.get_caducidad(usuario.telegram_id, scrapper_copia, True):
                        if len(texto + texto_agregar) >= 4000:
                            scrapper_copia.bot.send_message(scrapper_copia._admin, texto)
                            texto = ""

                        
                        texto += texto_agregar


                if texto != "<b>Información de los usuarios</b>:\n\n":
                    scrapper_copia.bot.send_message(scrapper_copia._admin, texto)

                # #recorrer los usuarios que no son administradores
                # for usuario_info in list(filter(lambda usuario_info, scrapper=scrapper: not usuario_info["telegram_id"] in [scrapper.creador, scrapper._admin], scrapper.collection.find({"tipo": "usuario"}).to_list())):

                
                #recorrer TODOS los usuarios
                for usuario_info in scrapper.collection.find({"tipo": "usuario"}).to_list():
                    
                    scrapper.collection.delete_many({"tipo": "usuario", "telegram_id": usuario_info["telegram_id"]})

                # if scrapper_copia.cola["uso"]:
                #     scrapper_copia.temp_dict[scrapper_copia.cola["uso"]]["cancelar_forzoso"] = True
                #     liberar_cola(scrapper_copia, scrapper_copia.cola["uso"], scrapper_copia.bot, False)

            if not scrapper_copia.entrada.usuarios or texto == "<b>Información de los usuarios</b>:\n\n":
                scrapper_copia.bot.send_message(scrapper_copia._admin, m_texto("Pues no, no tienes clientes a los que notificarles los cambios"))

            
            if scrapper_copia.cola["uso"] and scrapper_copia.temp_dict:
                scrapper_copia.local_creador_dict["reinicio_interrupcion"] = scrapper_copia.cola["uso"]

            res = {}
            for k,v in scrapper_copia.__getstate__().copy().items():
                if k in ["env", "_admin", "MONGO_URL", "bot", "webhook_url", "creador", "local_admin_dict", "local_creador_dict"]:
                    
                    res.update({k: v})


            scrapper_copia.__dict__ = res.copy()

            dict_guardar = {"scrapper": scrapper_copia}

            if scrapper.collection.find_one({"tipo": "telegram_bot", "telegram_id": scrapper_copia.bot.user.id}):
                
                scrapper.collection.update_one({"tipo": "telegram_bot", "telegram_id": scrapper_copia.bot.user.id}, {"$set": {"cookies" : dill.dumps(dict_guardar)}})

            else:
                scrapper.collection.insert_one({"_id": int(time.time()) + 1, "tipo": "telegram_bot", "telegram_id": scrapper.bot.user.id, "cookies" : dill.dumps(dict_guardar)})

            
                
                

        scrapper.bot.send_message(m.chat.id, m_texto("Operación realizada exitosamente :D No se volverá a guardar el estado de los bots en el cluster hasta que no se reinicie en el host"))

        return True

def comandos_creador(user, scrapper: scrapping, comando = False):

    if not user == scrapper.creador:
        return False

    if not comando:
        scrapper.bot.send_message(user, """
<u><b>Ayuda con los comandos avanzados</b></u>:
                                  
<code>/c s</code> - Captura de pantalla
<code>/c b</code> - breakpoint
<code>/c bots</code> - Muestra todos los bots y sus respectivos administradores
<code>/c del_db</code> [BOT_ID] - borra la base de datos y todos los datos de los bots (a excepcion de quien lo administra), en caso de que se le especifique un [BOT_ID] pues hace este proceso solamente en ese bot concretamente. Esto es útil para cuando hay actualizaciones en el codigo que requieren nuevos valores
<code>/c set_admin</code> (bot_id) (new_admin_id) - Establece un nuevo admin en un bot específico
""")
        return False


    elif re.search("del_db", comando.lower()):
        if re.search(r"\d+", comando.lower()):
            if scrapper.bot.get_chat(int(re.search(r"\d+", comando.lower()).group())):
                if scrapper.bot.get_chat(int(re.search(r"\d+", comando.lower()).group())).username.endswith("bot"):
                    msg = scrapper.bot.send_message(user, "Estás SEGURO que deseas eliminar todos los datos del bot: {} ({})?\n\nPodrán seguir usándolo pero luego del reinicio en el host el bot solamente conservará información importante cómo quien es el administrador, variables de entorno, etc".format(scrapper.bot.get_chat(int(re.search(r"\d+", comando.lower()).group())).first_name , "@" + scrapper.bot.get_chat(int(re.search(r"\d+", comando.lower()).group())).username), reply_markup=ReplyKeyboardMarkup(True, True).add("❌ Cancela!", "✅ Si, borrar todo de {}".format(scrapper.bot.get_chat(int(re.search(r"\d+", comando.lower()).group())).first_name), row_width=1))

                    scrapper.bot.register_next_step_handler(msg, borrar_db, scrapper, int(re.search(r"\d+", comando).group()))

                else:
                    comando.replace(re.search(r"\d+", comando).group(), "")
            else:
                comando.replace(re.search(r"\d+", comando).group(), "")
        
        if not re.search(r"\d+", comando):
            msg = scrapper.bot.send_message(user, "Estás SEGURO que deseas eliminar todos los datos de TODOS los bots?\n\nPodrán seguir usándolos pero luego del reinicio en el host los bot solamente conservarán información importante cómo quien es el administrador, variables de entorno, etc", reply_markup=ReplyKeyboardMarkup(True, True).add("❌ Cancela!", "✅ Si, borrar TODO", row_width=1))

            scrapper.bot.register_next_step_handler(msg, borrar_db, scrapper)

            return


    elif comando == "b":
        try:
            breakpoint()
            print("Estoy en el breakpoint")
        except:
            print("ocurrio un error con el breakpoint pero lo controlé, al parecer estás usando el host\n\nEste comando aquí es inserbible")

        return True
    
    elif re.search("set_admin", comando) and re.findall(r"\d+", comando) == 2:
        #/c set_admin <bot_id> <new_admin_id>
        if scrapper.bot.get_chat(int(re.findall(r"\d+", comando)[0])) and scrapper.bot.get_chat(int(re.findall(r"\d+", comando)[1])):

            if scrapper.collection.find_one({"tipo": "telegram_bot", "telegram_id": scrapper.bot.get_chat(int(re.findall(r"\d+", comando)[0])).id}):
                scrapper_copia = dill.loads(scrapper.collection.find_one({"tipo": "telegram_bot", "telegram_id": int(re.findall(r"\d+", comando)[0])})["cookies"])["scrapper"]

                scrapper_copia._admin = int(re.findall(r"\d+", comando)[1])
                scrapper_copia.env.update({"admin": int(re.findall(r"\d+", comando)[1])})
                scrapper_copia.administrar_BD(local=False)

                scrapper.bot.send_message(user, "Muy bien, ahora el nuevo admin de: @{} es: {}".format(scrapper.bot.get_chat(int(re.findall(r"\d+", comando)[0])).username, "@" + scrapper.bot.get_chat(int(re.findall(r"\d+", comando)[1])).username if scrapper.bot.get_chat(int(re.findall(r"\d+", comando)[1])).username else scrapper.bot.get_chat(int(re.findall(r"\d+", comando)[1])).first_name))

            else:
                scrapper.bot.send_message(user, "El ID del bot que ingresaste ni siquiera te pertenece!")

        else:
            scrapper.bot.send_message(user, "No has ingresado un ID correcto! ")

    elif comando == "bots":
        #muestra todos los bots en la base de datos
        texto = "<b>Lista de bots desplegados</b>:\n\n"
        for e, i in enumerate(scrapper.collection.find({"tipo": "telegram_bot"}).to_list()):

            if len(texto + "{} =>  <b>bot ID</b>: <code>{}</code>, <b>admin</b>: <code>{}</code>, <b>url</b>: {}\n\n".format(e, i["telegram_id"], dill.loads(i["cookies"])["scrapper"]._admin, dill.loads(i["cookies"])["scrapper"].env.get("webhook_url"))) >= 4000:

                scrapper.bot.send_message(user, texto)
                texto = ""
            

            texto += "{} =>  <b>bot ID</b>: <code>{}</code>, <b>admin</b>: <code>{}</code>, <b>url</b>: {}\n\n".format(e, i["telegram_id"], dill.loads(i["cookies"])["scrapper"]._admin, dill.loads(i["cookies"])["scrapper"].env.get("webhook_url"))

        scrapper.bot.send_message(user, texto)

        return True

        
    

    elif re.search("notificar_planes", comando.lower()):
        if scrapper.collection.find_one({"tipo": "datos"}).get("notificar_planes"):
            scrapper.creador_dict = {"notificar_planes": False}
            
        else:
            scrapper.creador_dict = {"notificar_planes": True}
        
    return False