const form=document.querySelector("#chat-form");
const input=document.querySelector("#message");
const send=document.querySelector("#send");
const conversation=document.querySelector("#conversation");
const welcome=document.querySelector("#welcome");
const charCount=document.querySelector("#char-count");
const sidebar=document.querySelector("#sidebar");
let conversationId=null;

function addMessage(role,text){
  welcome.hidden=true;
  const item=document.createElement("article");
  item.className="message "+role;
  const label=document.createElement("span");
  label.className="role";
  label.textContent=role==="user"?"YOU":"SERYEN";
  const body=document.createElement("div");
  body.textContent=text;
  item.append(label,body);
  conversation.append(item);
  item.scrollIntoView({behavior:"smooth",block:"end"});
  return body;
}

function resetConversation(){
  if(conversationId){
    fetch("/conversations/"+encodeURIComponent(conversationId),{method:"DELETE"}).catch(()=>{});
  }
  conversationId=null;
  conversation.replaceChildren();
  welcome.hidden=false;
  input.value="";
  input.style.height="auto";
  charCount.textContent="0 / 4000";
  sidebar.classList.remove("open");
  input.focus();
}

async function sendMessage(text){
  const clean=text.trim();
  if(!clean||send.disabled)return;
  addMessage("user",clean);
  input.value="";
  input.style.height="auto";
  charCount.textContent="0 / 4000";
  send.disabled=true;
  const pending=addMessage("assistant","Thinking through your question…");
  try{
    const response=await fetch("/chat",{
      method:"POST",
      headers:{"Content-Type":"application/json"},
      body:JSON.stringify({message:clean,conversation_id:conversationId})
    });
    const data=await response.json();
    if(!response.ok)throw new Error(data.detail||"The request could not be completed.");
    conversationId=data.conversation_id;
    pending.textContent=data.reply;
    if(Array.isArray(data.citations)&&data.citations.length){
      const list=document.createElement("div");
      list.className="citations";
      const heading=document.createElement("strong");
      heading.textContent="Reference library";
      list.append(heading);
      data.citations.forEach((source,index)=>{
        const row=document.createElement("div");
        row.className="citation";
        const label=document.createElement("span");
        label.textContent=`[${index+1}] ${source.title}`;
        row.append(label);
        const details=[source.author,source.publisher,source.published_year].filter(Boolean).join(" · ");
        if(details){const meta=document.createElement("small");meta.textContent=details;row.append(meta);}
        if(source.url&&/^https?:\/\//i.test(source.url)){
          const link=document.createElement("a");link.href=source.url;link.target="_blank";link.rel="noopener noreferrer";link.textContent="Open reference";row.append(link);
        }
        list.append(row);
      });
      pending.parentElement.append(list);
    }
  }catch(error){
    pending.textContent="I couldn't complete that request. "+error.message;
  }finally{
    send.disabled=false;
    input.focus();
  }
}

form.addEventListener("submit",event=>{event.preventDefault();sendMessage(input.value);});
input.addEventListener("input",()=>{
  input.style.height="auto";
  input.style.height=Math.min(input.scrollHeight,160)+"px";
  charCount.textContent=input.value.length+" / 4000";
});
document.querySelectorAll("[data-prompt]").forEach(button=>button.addEventListener("click",()=>sendMessage(button.dataset.prompt)));
document.querySelector("#new-chat").addEventListener("click",resetConversation);
document.querySelector("#home-link").addEventListener("click",resetConversation);
document.querySelector("#mobile-menu").addEventListener("click",()=>sidebar.classList.toggle("open"));
document.addEventListener("click",event=>{
  if(window.innerWidth<=760&&sidebar.classList.contains("open")&&!sidebar.contains(event.target)&&!event.target.closest("#mobile-menu"))sidebar.classList.remove("open");
});
input.addEventListener("keydown",event=>{
  if(event.key==="Enter"&&!event.shiftKey){event.preventDefault();form.requestSubmit();}
});
