# Relatório de Análise de Segurança

##  Resumo da Arquitetura e Postura de Segurança

O projeto, identificado como `juice-shop-source`, é construído sobre a estrutura Express.js, indicando uma aplicação web Node.js. A arquitetura revela uma vasta superfície de ataque com múltiplos endpoints para operações CRUD (Create, Read, Update, Delete) em entidades como Usuários, Produtos, Cestas, Cartões e Endereços, além de funcionalidades de autenticação (incluindo 2FA), upload de arquivos e módulos administrativos. A presença de um grande número de endpoints, muitos dos quais permitem manipulação de dados (POST, PUT, DELETE), exige validação de entrada rigorosa e controles de autorização robustos.

A análise inicial de fatos validados aponta para fragilidades críticas na postura de segurança. Foram identificados riscos diretos como injeção SQL, exposição de segredos no código-fonte e vulnerabilidades de Cross-Site Scripting (XSS). Estes achados são indicadores de que a aplicação pode carecer de práticas de codificação segura consistentes e validações de segurança em camadas, expondo-a a ataques comuns e potencialmente severos. A gestão de uploads de arquivos e as APIs de autenticação e administração representam pontos de alto risco que necessitam de atenção imediata e reforço de segurança.

##  Modelo de Ameaças STRIDE

| Categoria STRIDE       | Descrição do Risco                                                                           | Evidência (Arquivo:Linha)                               |
| :--------------------- | :------------------------------------------------------------------------------------------- | :------------------------------------------------------ |
| **T**ampering with Data | Potencial para injeção de comandos SQL maliciosos, levando a acesso, modificação ou exclusão não autorizada de dados no banco de dados. | `data/static/codefixes/dbSchemaChallenge_1.ts:5`        |
| **I**nformation Disclosure | Uma senha de teste (`IamUsedForTesting`) é exposta diretamente no código-fonte do frontend, podendo ser explorada para acesso indevido ou como indicativo de outras credenciais fracas. | `frontend/src/app/login/login.component.ts:53`          |
| **T**ampering with Data / **S**poofing Identity | O uso de `innerHTML` sem sanitização adequada permite a injeção de scripts maliciosos (XSS), possibilitando sequestro de sessão, desfiguração da interface ou roubo de informações do usuário. | `frontend/src/hacking-instructor/index.ts:122`          |

