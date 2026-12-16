import {api,session} from '../services/api.js';
import {h,Field,message} from '../components/ui.js';
export class AuthPage extends React.Component {
  constructor(p){super(p);this.state={email:'',password:'',display_name:'',busy:false,error:''};}
  async submit(e){e.preventDefault();this.setState({busy:true,error:''});try{
    const {email,password,display_name}=this.state;
    if(this.props.register){await api('/auth/register','POST',{email,password,display_name});this.props.onRegistered();}
    else{const data=await api('/auth/login','POST',{email,password});session.set(data.access_token);this.props.onLogin(data.user);}
  }catch(e){this.setState({error:e.message,busy:false});}}
  render(){const r=this.props.register,s=this.state;
    const field=(name,label,type,props={})=>h(Field,{name,label,type,value:s[name],onChange:v=>this.setState({[name]:v}),...props});
    return h('section',{className:'auth-card'},h('p',{className:'eyebrow'},'КОРПОРАТИВНИЙ РЕЄСТР'),h('h1',null,r?'Реєстрація':'Вхід до системи'),h('p',{className:'muted'},'Керуйте обладнанням та його станом.'),message(s.error),h('form',{onSubmit:e=>this.submit(e)},r?field('display_name','Ім’я','text',{minLength:2}):null,field('email','Електронна пошта','email'),field('password','Пароль','password',r?{minLength:8,placeholder:'Щонайменше 8 символів'}:{}),h('button',{className:'primary',disabled:s.busy},s.busy?'Завантаження…':r?'Зареєструватися':'Увійти')),h('a',{href:r?'#/login':'#/register'},r?'Уже маєте акаунт? Увійти':'Створити обліковий запис'));
  }
}
