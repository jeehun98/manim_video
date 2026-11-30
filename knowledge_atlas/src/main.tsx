import React, {useState} from 'react';
import {createRoot} from 'react-dom/client';
import concepts from '../data/concepts.json';
import {searchConcepts} from '../knowledge/retrieval.mjs';
import {type Concept, type Relation, relationLabels, verificationLabels} from './model';
import relationData from '../data/relations.json';
import katex from 'katex';
import 'katex/dist/katex.min.css';
import './style.css';

const inventory = {concepts};
const relations = relationData as Relation[];
const nameOf = (id:string) => concepts.find(n=>n.id===id)?.name ?? id;
function ConceptInformation({concept}:{concept:Concept}) {
  const attached = relations.filter(r=>r.source===concept.id||r.target===concept.id);
  return <details className="concept-record">
    <summary><div className="term"><strong>{concept.name}</strong><span lang="en">{concept.aliases.find(alias=>/^[a-z]/i.test(alias))}</span></div><div className="term-overview"><p>{concept.description}</p><span className="coverage">관계 {attached.length} · 수식 {concept.formula?'있음':'없음'}<span className="open-label">저장 정보 보기</span></span></div></summary>
    <div className="record-body">
      <dl className="record-fields"><dt>ID</dt><dd><code>{concept.id}</code></dd><dt>분류</dt><dd>{concept.domain} · {concept.type}</dd></dl>
      <h3>등록된 수식</h3>{concept.formula?<div className="record-formula" dangerouslySetInnerHTML={{__html:katex.renderToString(concept.formula,{throwOnError:false,trust:false,displayMode:true})}}/>:<p className="not-recorded">미등록</p>}
      <h3>등록된 개념 연결 · {attached.length}</h3>{attached.length?<ul className="record-list">{attached.map(r=><li className="connection-item" key={r.id}><span>{nameOf(r.source)} {r.directed?'→':'—'} {nameOf(r.target)}</span><span>{relationLabels[r.type]??r.type} · {verificationLabels[r.verificationStatus]}</span></li>)}</ul>:<p className="not-recorded">등록된 연결이 없습니다. 관련 개념이 없다는 뜻은 아닙니다.</p>}
    </div>
  </details>;
}
const domains = [...new Set(concepts.map(concept => concept.domain))]
  .sort((a, b) => a.localeCompare(b, 'ko'));

function App() {
  const [query, setQuery] = useState('');
  const [domain, setDomain] = useState('');
  const matches: Concept[] = searchConcepts(inventory, query, {domain});
  const groups = new Map<string, Concept[]>();
  for (const concept of matches) {
    const group = groups.get(concept.domain) ?? [];
    group.push(concept);
    groups.set(concept.domain, group);
  }

  return (
    <main>
      <header>
        <h1>Knowledge Atlas</h1>
        <p>수학·물리 키워드 목록 · 항목을 펼쳐 저장된 정보와 포함 범위 확인</p>
      </header>

      <div className="filters">
        <label>
          키워드 검색
          <input
            type="search"
            placeholder="예: 솔리톤, Fourier, PDE"
            value={query}
            onChange={event => setQuery(event.target.value)}
          />
        </label>
        <label>
          분야
          <select value={domain} onChange={event => setDomain(event.target.value)}>
            <option value="">전체 분야</option>
            {domains.map(name => <option key={name}>{name}</option>)}
          </select>
        </label>
      </div>

      <p className="result-count" role="status">
        {matches.length === concepts.length
          ? `전체 ${concepts.length}개`
          : `전체 ${concepts.length}개 중 ${matches.length}개`}
      </p>
      {matches.length === 0 && <p className="empty">일치하는 키워드가 없습니다.</p>}

      {domains.map(name => {
        const group = groups.get(name);
        if (!group) return null;
        return (
          <section key={name}>
            <h2>{name}</h2>
            <ul>
              {group.map(concept => (
                <li className="concept-entry" key={concept.id}><ConceptInformation concept={concept}/></li>
              ))}
            </ul>
          </section>
        );
      })}
    </main>
  );
}

createRoot(document.getElementById('root')!).render(<App />);
