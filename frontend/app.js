import {api,session} from './services/api.js';
import {h,button,message} from './components/ui.js';
import {AuthPage} from './pages/auth.js';
import {AssetsPage} from './pages/assets.js';
import {OperationsPage} from './pages/operations.js';
class App extends React.Component{
 constructor(p){super(p);this.state={user:null,checking:!!session.token,route:location.hash.slice(2)||'assets',notice:''};this.route=()=>this.setState({route:location.hash.slice(2)||'assets'});this.expire=()=>{this.setState({user:null,checking:false,notice:'Сесія завершена. Увійдіть повторно.'});location.hash='/login';};}
 componentDidMount(){window.addEventListener('hashchange',this.route);window.addEventListener('session-expired',this.expire);if(session.token)api('/auth/me').then(user=>this.setState({user,checking:false})).catch(this.expire);else if(!['login','register'].includes(this.state.route))location.hash='/login';}
 componentDidUpdate(){if(!this.state.checking&&!this.state.user&&!['login','register'].includes(this.state.route))location.hash='/login';}
 login(user){this.setState({user,notice:''});location.hash='/assets';}
 logout(){session.clear();this.setState({user:null,notice:'Ви вийшли із системи'});location.hash='/login';}
 render(){const {user,route,checking,notice}=this.state;let page;if(checking)page=h('p',null,'Перевірка сесії…');else if(!user)page=h(AuthPage,{key:route,register:route==='register',onLogin:u=>this.login(u),onRegistered:()=>{this.setState({notice:'Реєстрація успішна. Увійдіть.'});location.hash='/login';}});else if(['assignments','incidents','users'].includes(route)&&(route!=='users'||user.role!=='employee'))page=h(OperationsPage,{key:route,page:route,user});else page=h(AssetsPage,{user});
 const nav=user?h('nav',null,h('a',{href:'#/assets'},'Обладнання'),h('a',{href:'#/assignments'},'Призначення'),h('a',{href:'#/incidents'},'Несправності'),user.role!=='employee'?h('a',{href:'#/users'},'Користувачі'):null):null;
 return h('div',null,h('header',null,h('a',{className:'brand',href:'#/assets'},h('span',{className:'logo'},'IT'),'Asset Manager'),nav,user?h('div',{className:'account'},h('span',null,user.display_name+' · '+user.role),button('Вихід',()=>this.logout())):null),h('main',null,message(notice,'success'),page),h('footer',null,'IT Asset Manager · навчальний проєкт ТРВД'));
 }
}
const root=document.getElementById('root');if(ReactDOM.createRoot)ReactDOM.createRoot(root).render(h(App));else ReactDOM.render(h(App),root);
