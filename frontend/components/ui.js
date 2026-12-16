export const h=React.createElement;
export function Field({label,name,type='text',value,onChange,options,required=true,...props}){
  const attrs={name,value,onChange:e=>onChange(e.target.value),required,...props};
  return h('label',{className:'field'},label,options?h('select',attrs,options.map(x=>h('option',{key:x.value,value:x.value},x.label))):h('input',{...attrs,type}));
}
export const button=(label,fn,cls='secondary')=>h('button',{type:'button',className:cls,onClick:fn},label);
export const message=(text,cls='error')=>text?h('div',{className:cls,role:'status'},text):null;
export const statusNames={working:'Справне',repair:'Ремонт',retired:'Списане',new:'Нова',in_progress:'У роботі',closed:'Закрита'};
