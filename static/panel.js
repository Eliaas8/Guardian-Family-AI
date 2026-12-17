const el = id => document.getElementById(id)
let token = "", editando = null
async function api(ruta, method="GET", datos) {
  const res = await fetch("/api/"+ruta, {method, headers:{
    Authorization:"Bearer "+token, "Content-Type":"application/json"},
    body:JSON.stringify(datos),cache:"no-store"})
  const json = await res.json()
  if (!res.ok) throw Error(json.error)
  return json
}
function tabla(id, filas, acciones={}) {
  const caja = el(id)
  caja.replaceChildren()
  if (!filas.length) { caja.textContent="Sin registros"; return }
  const tabla = document.createElement("table")
  const titulos = tabla.insertRow()
  const campos = Object.keys(filas[0])
  const botones = Object.entries(acciones)
  for (const campo of campos.concat(botones.length?["Gestión"]:[])) {
    const th = document.createElement("th")
    th.textContent = campo
    titulos.append(th)
  }
  for (const fila of filas) {
    const tr = tabla.insertRow()
    for (const campo of campos) tr.insertCell().textContent=fila[campo]
    if (!botones.length) continue
    const celda = tr.insertCell()
    for (const [texto, accion] of botones) {
      const boton = document.createElement("button")
      boton.textContent=texto
      boton.onclick=()=>accion(fila)
      celda.append(boton)
    }
  }
  caja.append(tabla)
}
async function cargar() {
  const equipos = await api("equipos")
  el("titulo").textContent = "Familia de "+equipos[0].tutor
  for (const id of ["persona","perfil"]) {
    const menu=el(id), previo=menu.value
    menu.replaceChildren()
    for (const e of equipos) menu.add(new Option(e.equipo+" · "+e.perfil,e.perfil_id))
    if (previo) menu.value=previo
  }
  const resumen=await api("resumen")
  el("cifras").replaceChildren()
  for (const nombre of ["eventos","bloqueos","pendientes"]) {
    const tarjeta=document.createElement("article")
    tarjeta.textContent=nombre.toUpperCase()
    const numero=document.createElement("b")
    numero.textContent=resumen.reduce((s,f)=>s+f[nombre],0)
    tarjeta.append(numero)
    el("cifras").append(tarjeta)
  }
  tabla("eventos",await api("eventos"))
  tabla("alertas",await api("alertas"),{Atender:f=>cambiar("alertas/"+f.id,"PUT")})
  tabla("reglas",await api("reglas"),{Editar:f=>{
    editando=f.id
    el("perfil").value=f.perfil_id
    for (const campo of ["categoria","riesgo","accion"]) el(campo).value=f[campo]
    el("guardar").textContent="Guardar #"+f.id
  },Eliminar:f=>{
    if (confirm("¿Eliminar regla "+f.id+"?")) cambiar("reglas/"+f.id,"DELETE")
  }})
  el("login").hidden=true
  el("login").style.display="none"
  el("panel").hidden=false
  el("aviso").textContent=""
}
async function cambiar(ruta,metodo,datos) {
  const r=await api(ruta,metodo,datos)
  el("mensaje").textContent=""
  if (ruta.startsWith("reglas")) el("editor").reset()
  if (ruta==="eventos") el("resultado").textContent=r.guardado?
    "Evento #"+r.id+" · "+r.categoria+" · riesgo "+r.riesgo+" · "+r.accion:"Permitir · sin registro"
  await cargar()
}
window.onunhandledrejection=e=>{
  el("aviso").textContent=e.reason.message
  el("aviso").scrollIntoView()
}
el("login").onsubmit=e=>{
  e.preventDefault()
  token=el("clave").value.trim()
  el("clave").value=""
  cargar()
}
el("actualizar").onclick=cargar
el("visita").onsubmit=e=>{
  e.preventDefault()
  cambiar("eventos","POST",{perfil_id:Number(el("persona").value),dominio:el("sitio").value})
}
el("editor").onreset=()=>{editando=null; el("guardar").textContent="Crear regla"}
el("editor").onsubmit=e=>{
  e.preventDefault()
  cambiar(editando?"reglas/"+editando:"reglas",editando?"PUT":"POST",{
    perfil_id:Number(el("perfil").value),categoria:el("categoria").value,
    riesgo:el("riesgo").value,accion:el("accion").value
  }).catch(error=>el("mensaje").textContent=error.message)
}
