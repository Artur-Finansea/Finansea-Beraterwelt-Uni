import {useEffect, useRef, useState} from 'react'
import {api} from './api'

export function adjust(products, patches, scope, field, value) {
    return products.map((p,i)=>{
        const patch={...patches?.[i]}
        if(scope==='all'||scope===String(i)){
            if(value===p[field])delete patch[field]
            else patch[field]=value
        }
        return patch
    })
}

export function useReport(base,request,enabled){
    const [result,set]=useState(null)
    const serial=enabled?JSON.stringify(request):null
    const latest=useRef(null)
    useEffect(()=>{
        if(!serial)return
        const controller=new AbortController()
        latest.current=controller
        const timer=setTimeout(async()=>{
            try{
                const data=await api(base+'/report','POST',JSON.parse(serial))
                if(!controller.signal.aborted)set(data.status?{serial,issue:data}:{serial,view:data})
            }catch(e){
                if(!controller.signal.aborted)set({serial,error:e.message})
            }
        },240)
        return ()=>{controller.abort();clearTimeout(timer)}
    },[serial,base])
    return {latest,serial,...(serial&&serial===result?.serial?result:{})}
}
