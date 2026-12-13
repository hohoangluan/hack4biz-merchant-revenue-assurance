(function (Finora) {
'use strict';
const ids={owner:'ACC-LEHA',accountant:'ACC-MAI',accountant2:'ACC-KHOA'};
const params=new URLSearchParams(location.search);
const explicit=params.get('mock')==='1';
let selected=params.get('principal');try{selected||=sessionStorage.getItem('finora.principal');}catch{}
if(!Object.values(ids).includes(selected))selected=['#workspace','#knowledge'].includes(location.hash)?ids.accountant:ids.owner;
const identity={get id(){return selected;},get roleKey(){return Object.keys(ids).find(key=>ids[key]===selected);},select(key){if(!ids[key])return;selected=ids[key];try{sessionStorage.setItem('finora.principal',selected);}catch{}},ids};
const mockScopes=new Set();
function scope(path){const parts=path.split('?')[0].split('/');return parts[2]==='principals'?'principals':`${selected}:${parts[3]}:${parts[4]==='knowledge'?'knowledge':'workspace'}`;}
async function request(path,payload){const key=scope(path);if(!explicit&&!mockScopes.has(key))try{return await Finora.api.request(path,payload===undefined?{}:{method:'POST',payload});}catch(error){if(error.status!==404||!['not found','route_not_found','endpoint_not_found'].includes(error.code))throw error;mockScopes.add(key);}return Finora.data.accountantMock.handle(path,payload===undefined?'GET':'POST',payload,selected);}
Finora.identity=identity;
Finora.accountantApi={request,explicit,isMock:path=>explicit||mockScopes.has(scope(path))};
})(window.Finora);
