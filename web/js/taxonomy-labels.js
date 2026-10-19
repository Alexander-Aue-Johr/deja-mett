/** Display preferences never change a code, assignment, or source quotation. */
const schemes=new Set(['jrc','capri','jrc_csp','eurostat_animals']);
const remembered=new Map();
export const TAXONOMY_LANGUAGE_KEY='deja-mett.taxonomy-language.';

export function taxonomyLabel(node,language='de'){
 if(!node)return '';
 const lang=language==='en'?'en':'de';
 return node.labels?.[lang]||(lang==='en'?node.original_label:null)||node.label||node.code||node.id||'';
}

export function taxonomySearchText(node){
 const aliases=Array.isArray(node?.search_aliases)?node.search_aliases:Object.values(node?.search_aliases||{}).flat();
 return [node?.id,node?.code,node?.labels?.de,node?.labels?.en,node?.label,node?.original_label,node?.namespace,...(node?.aliases||[]),...aliases.map(alias=>typeof alias==='string'?alias:alias.value||alias.text||alias.label||'')].filter(Boolean).join(' ');
}

export function getTaxonomyLanguage(scheme){
 if(!schemes.has(scheme))return 'de';
 if(remembered.has(scheme))return remembered.get(scheme);
 let language='de';
 try{if(globalThis.localStorage?.getItem(TAXONOMY_LANGUAGE_KEY+scheme)==='en')language='en';}catch{/* Session-only preference remains available. */}
 remembered.set(scheme,language);return language;
}

export function setTaxonomyLanguage(scheme,language){
 if(!schemes.has(scheme))return 'de';
 const lang=language==='en'?'en':'de';remembered.set(scheme,lang);
 try{globalThis.localStorage?.setItem(TAXONOMY_LANGUAGE_KEY+scheme,lang);}catch{/* Storage can be disabled in private/local browsing. */}
 return lang;
}

// Inline flags also render in Windows browsers without emoji flag support.
const flags={
 de:'<svg viewBox="0 0 30 20" class="taxonomy-flag" aria-hidden="true"><path fill="#171717" d="M0 0h30v7H0z"/><path fill="#ce202b" d="M0 7h30v6H0z"/><path fill="#f3c434" d="M0 13h30v7H0z"/></svg>',
 en:'<svg viewBox="0 0 30 20" class="taxonomy-flag" aria-hidden="true"><path fill="#183b73" d="M0 0h30v20H0z"/><path stroke="#fff" stroke-width="5" d="m0 0 30 20M30 0 0 20"/><path stroke="#c92538" stroke-width="2" d="m0 0 30 20M30 0 0 20"/><path stroke="#fff" stroke-width="7" d="M15 0v20M0 10h30"/><path stroke="#c92538" stroke-width="4" d="M15 0v20M0 10h30"/></svg>'
};

export function taxonomyLanguageToggle(scheme,language=getTaxonomyLanguage(scheme),context='dialog'){
 if(!schemes.has(scheme))return '';
 const attr=context==='filter'?'data-class-language':'data-tax-language';
 return `<div class="taxonomy-language" role="group" aria-label="Sprache der Klassifikationslabels">${['de','en'].map(lang=>`<button type="button" ${attr}="${lang}" data-language-scheme="${scheme}" aria-pressed="${language===lang}" title="${lang==='de'?'Deutsche Labels':'English labels'}" aria-label="${lang==='de'?'Deutsche Klassifikationslabels':'English classification labels'}">${flags[lang]}<span>${lang.toUpperCase()}</span></button>`).join('')}</div>`;
}
