# Analise de Repositorio – C:\Users\mathe\Desktop\workspace\tcc\tcc-codigos\data\juice-shop-source
## Resumo Arquitetural
- Arquitetura: monolito
- Frameworks: express
- Bancos de dados: mongodb, redis

## Endpoints Detectados
| Metodo | Path | Arquivo |
|--------|------|---------|
| OPTIONS | * | server.ts |
| GET | / | dataErasure.ts |
| POST | / | dataErasure.ts |
| GET | /api/Addresss | server.ts |
| GET | /api/Addresss | changeProductChallenge_1.ts |
| GET | /api/Addresss | changeProductChallenge_2.ts |
| GET | /api/Addresss | changeProductChallenge_3_correct.ts |
| GET | /api/Addresss | changeProductChallenge_4.ts |
| POST | /api/Addresss | server.ts |
| POST | /api/Addresss | changeProductChallenge_1.ts |
| POST | /api/Addresss | changeProductChallenge_2.ts |
| POST | /api/Addresss | changeProductChallenge_3_correct.ts |
| POST | /api/Addresss | changeProductChallenge_4.ts |
| DELETE | /api/Addresss/:id | server.ts |
| DELETE | /api/Addresss/:id | changeProductChallenge_1.ts |
| DELETE | /api/Addresss/:id | changeProductChallenge_2.ts |
| DELETE | /api/Addresss/:id | changeProductChallenge_3_correct.ts |
| DELETE | /api/Addresss/:id | changeProductChallenge_4.ts |
| GET | /api/Addresss/:id | server.ts |
| GET | /api/Addresss/:id | changeProductChallenge_1.ts |
| GET | /api/Addresss/:id | changeProductChallenge_2.ts |
| GET | /api/Addresss/:id | changeProductChallenge_3_correct.ts |
| GET | /api/Addresss/:id | changeProductChallenge_4.ts |
| PUT | /api/Addresss/:id | server.ts |
| PUT | /api/Addresss/:id | changeProductChallenge_1.ts |
| PUT | /api/Addresss/:id | changeProductChallenge_2.ts |
| PUT | /api/Addresss/:id | changeProductChallenge_3_correct.ts |
| PUT | /api/Addresss/:id | changeProductChallenge_4.ts |
| POST | /api/BasketItems | server.ts |
| POST | /api/BasketItems | changeProductChallenge_1.ts |
| POST | /api/BasketItems | changeProductChallenge_2.ts |
| POST | /api/BasketItems | changeProductChallenge_3_correct.ts |
| POST | /api/BasketItems | changeProductChallenge_4.ts |
| PUT | /api/BasketItems/:id | server.ts |
| PUT | /api/BasketItems/:id | changeProductChallenge_1.ts |
| PUT | /api/BasketItems/:id | changeProductChallenge_2.ts |
| PUT | /api/BasketItems/:id | changeProductChallenge_3_correct.ts |
| PUT | /api/BasketItems/:id | changeProductChallenge_4.ts |
| GET | /api/Cards | server.ts |
| GET | /api/Cards | changeProductChallenge_1.ts |
| GET | /api/Cards | changeProductChallenge_2.ts |
| GET | /api/Cards | changeProductChallenge_3_correct.ts |
| GET | /api/Cards | changeProductChallenge_4.ts |
| POST | /api/Cards | server.ts |
| POST | /api/Cards | changeProductChallenge_1.ts |
| POST | /api/Cards | changeProductChallenge_2.ts |
| POST | /api/Cards | changeProductChallenge_3_correct.ts |
| POST | /api/Cards | changeProductChallenge_4.ts |
| DELETE | /api/Cards/:id | server.ts |
| DELETE | /api/Cards/:id | changeProductChallenge_1.ts |
| DELETE | /api/Cards/:id | changeProductChallenge_2.ts |
| DELETE | /api/Cards/:id | changeProductChallenge_3_correct.ts |
| DELETE | /api/Cards/:id | changeProductChallenge_4.ts |
| GET | /api/Cards/:id | server.ts |
| GET | /api/Cards/:id | changeProductChallenge_1.ts |
| GET | /api/Cards/:id | changeProductChallenge_2.ts |
| GET | /api/Cards/:id | changeProductChallenge_3_correct.ts |
| GET | /api/Cards/:id | changeProductChallenge_4.ts |
| PUT | /api/Cards/:id | server.ts |
| PUT | /api/Cards/:id | changeProductChallenge_1.ts |
| PUT | /api/Cards/:id | changeProductChallenge_2.ts |
| PUT | /api/Cards/:id | changeProductChallenge_3_correct.ts |
| PUT | /api/Cards/:id | changeProductChallenge_4.ts |
| POST | /api/Challenges | server.ts |
| POST | /api/Challenges | changeProductChallenge_1.ts |
| POST | /api/Challenges | changeProductChallenge_2.ts |
| POST | /api/Challenges | changeProductChallenge_3_correct.ts |
| POST | /api/Challenges | changeProductChallenge_4.ts |
| GET | /api/Complaints | server.ts |
| GET | /api/Complaints | changeProductChallenge_1.ts |
| GET | /api/Complaints | changeProductChallenge_2.ts |
| GET | /api/Complaints | changeProductChallenge_3_correct.ts |
| GET | /api/Complaints | changeProductChallenge_4.ts |
| POST | /api/Complaints | server.ts |
| POST | /api/Complaints | changeProductChallenge_1.ts |
| POST | /api/Complaints | changeProductChallenge_2.ts |
| POST | /api/Complaints | changeProductChallenge_3_correct.ts |
| POST | /api/Complaints | changeProductChallenge_4.ts |
| GET | /api/Deliverys | server.ts |
| GET | /api/Deliverys | changeProductChallenge_1.ts |
| GET | /api/Deliverys | changeProductChallenge_2.ts |
| GET | /api/Deliverys | changeProductChallenge_3_correct.ts |
| GET | /api/Deliverys | changeProductChallenge_4.ts |
| GET | /api/Deliverys/:id | server.ts |
| GET | /api/Deliverys/:id | changeProductChallenge_1.ts |
| GET | /api/Deliverys/:id | changeProductChallenge_2.ts |
| GET | /api/Deliverys/:id | changeProductChallenge_3_correct.ts |
| GET | /api/Deliverys/:id | changeProductChallenge_4.ts |
| POST | /api/Feedbacks | server.ts |
| POST | /api/Feedbacks | server.ts |
| POST | /api/Feedbacks | server.ts |
| PUT | /api/Feedbacks/:id | server.ts |
| PUT | /api/Feedbacks/:id | changeProductChallenge_1.ts |
| PUT | /api/Feedbacks/:id | changeProductChallenge_2.ts |
| PUT | /api/Feedbacks/:id | changeProductChallenge_3_correct.ts |
| PUT | /api/Feedbacks/:id | changeProductChallenge_4.ts |
| GET | /api/PrivacyRequests | server.ts |
| GET | /api/PrivacyRequests | changeProductChallenge_1.ts |
| GET | /api/PrivacyRequests | changeProductChallenge_2.ts |
| GET | /api/PrivacyRequests | changeProductChallenge_3_correct.ts |
| GET | /api/PrivacyRequests | changeProductChallenge_4.ts |
| POST | /api/PrivacyRequests | server.ts |
| POST | /api/PrivacyRequests | changeProductChallenge_1.ts |
| POST | /api/PrivacyRequests | changeProductChallenge_2.ts |
| POST | /api/PrivacyRequests | changeProductChallenge_3_correct.ts |
| POST | /api/PrivacyRequests | changeProductChallenge_4.ts |
| POST | /api/Products | server.ts |
| POST | /api/Products | changeProductChallenge_1.ts |
| POST | /api/Products | changeProductChallenge_3_correct.ts |
| POST | /api/Products | changeProductChallenge_4.ts |
| DELETE | /api/Products/:id | server.ts |
| DELETE | /api/Products/:id | changeProductChallenge_1.ts |
| DELETE | /api/Products/:id | changeProductChallenge_3_correct.ts |
| DELETE | /api/Products/:id | changeProductChallenge_4.ts |
| PUT | /api/Products/:id | server.ts |
| PUT | /api/Products/:id | changeProductChallenge_3_correct.ts |
| PUT | /api/Products/:id | changeProductChallenge_4.ts |
| POST | /api/Quantitys | server.ts |
| POST | /api/Quantitys | changeProductChallenge_1.ts |
| POST | /api/Quantitys | changeProductChallenge_2.ts |
| POST | /api/Quantitys | changeProductChallenge_3_correct.ts |
| POST | /api/Quantitys | changeProductChallenge_4.ts |
| DELETE | /api/Quantitys/:id | server.ts |
| DELETE | /api/Quantitys/:id | changeProductChallenge_1.ts |
| DELETE | /api/Quantitys/:id | changeProductChallenge_2.ts |
| DELETE | /api/Quantitys/:id | changeProductChallenge_3_correct.ts |
| DELETE | /api/Quantitys/:id | changeProductChallenge_4.ts |
| GET | /api/Recycles | server.ts |
| GET | /api/Recycles | changeProductChallenge_1.ts |
| GET | /api/Recycles | changeProductChallenge_2.ts |
| GET | /api/Recycles | changeProductChallenge_3_correct.ts |
| GET | /api/Recycles | changeProductChallenge_4.ts |
| POST | /api/Recycles | server.ts |
| POST | /api/Recycles | changeProductChallenge_1.ts |
| POST | /api/Recycles | changeProductChallenge_2.ts |
| POST | /api/Recycles | changeProductChallenge_3_correct.ts |
| POST | /api/Recycles | changeProductChallenge_4.ts |
| DELETE | /api/Recycles/:id | server.ts |
| DELETE | /api/Recycles/:id | changeProductChallenge_1.ts |
| DELETE | /api/Recycles/:id | changeProductChallenge_2.ts |
| DELETE | /api/Recycles/:id | changeProductChallenge_3_correct.ts |
| DELETE | /api/Recycles/:id | changeProductChallenge_4.ts |
| GET | /api/Recycles/:id | server.ts |
| GET | /api/Recycles/:id | changeProductChallenge_1.ts |
| GET | /api/Recycles/:id | changeProductChallenge_2.ts |
| GET | /api/Recycles/:id | changeProductChallenge_3_correct.ts |
| GET | /api/Recycles/:id | changeProductChallenge_4.ts |
| PUT | /api/Recycles/:id | server.ts |
| PUT | /api/Recycles/:id | changeProductChallenge_1.ts |
| PUT | /api/Recycles/:id | changeProductChallenge_2.ts |
| PUT | /api/Recycles/:id | changeProductChallenge_3_correct.ts |
| PUT | /api/Recycles/:id | changeProductChallenge_4.ts |
| GET | /api/SecurityAnswers | server.ts |
| GET | /api/SecurityAnswers | changeProductChallenge_1.ts |
| GET | /api/SecurityAnswers | changeProductChallenge_2.ts |
| GET | /api/SecurityAnswers | changeProductChallenge_3_correct.ts |
| GET | /api/SecurityAnswers | changeProductChallenge_4.ts |
| POST | /api/SecurityQuestions | server.ts |
| POST | /api/SecurityQuestions | changeProductChallenge_1.ts |
| POST | /api/SecurityQuestions | changeProductChallenge_2.ts |
| POST | /api/SecurityQuestions | changeProductChallenge_3_correct.ts |
| POST | /api/SecurityQuestions | changeProductChallenge_4.ts |
| GET | /api/Users | server.ts |
| GET | /api/Users | changeProductChallenge_1.ts |
| GET | /api/Users | changeProductChallenge_2.ts |
| GET | /api/Users | changeProductChallenge_3_correct.ts |
| GET | /api/Users | changeProductChallenge_4.ts |
| POST | /api/Users | server.ts |
| POST | /api/Users | server.ts |
| POST | /api/Users | server.ts |
| POST | /api/Users | server.ts |
| POST | /b2b/v2/orders | server.ts |
| POST | /file-upload | server.ts |
| GET | /metrics | server.ts |
| GET | /metrics | exposedMetricsChallenge_1.ts |
| GET | /metrics | exposedMetricsChallenge_2.ts |
| GET | /metrics | exposedMetricsChallenge_3_correct.ts |
| GET | /profile | server.ts |
| POST | /profile | server.ts |
| POST | /profile/image/file | server.ts |
| POST | /profile/image/url | server.ts |
| GET | /promotion | server.ts |
| GET | /redirect | server.ts |
| POST | /rest/2fa/disable | server.ts |
| POST | /rest/2fa/setup | server.ts |
| GET | /rest/2fa/status | server.ts |
| POST | /rest/2fa/verify | server.ts |
| GET | /rest/admin/application-configuration | server.ts |
| GET | /rest/admin/application-version | server.ts |
| GET | /rest/basket/:id | server.ts |
| POST | /rest/basket/:id/checkout | server.ts |
| PUT | /rest/basket/:id/coupon/:coupon | server.ts |
| GET | /rest/captcha | server.ts |
| POST | /rest/chatbot/respond | server.ts |
| GET | /rest/chatbot/status | server.ts |
| GET | /rest/continue-code | server.ts |
| GET | /rest/continue-code-findIt | server.ts |
| PUT | /rest/continue-code-findIt/apply/:continueCode | server.ts |
| GET | /rest/continue-code-fixIt | server.ts |
| PUT | /rest/continue-code-fixIt/apply/:continueCode | server.ts |
| PUT | /rest/continue-code/apply/:continueCode | server.ts |
| GET | /rest/country-mapping | server.ts |
| GET | /rest/deluxe-membership | server.ts |
| POST | /rest/deluxe-membership | server.ts |
| GET | /rest/image-captcha | server.ts |
| GET | /rest/languages | server.ts |
| GET | /rest/memories | server.ts |
| POST | /rest/memories | server.ts |
| GET | /rest/order-history | server.ts |
| PUT | /rest/order-history/:id/delivery-status | server.ts |
| GET | /rest/order-history/orders | server.ts |
| GET | /rest/products/:id/reviews | server.ts |
| PUT | /rest/products/:id/reviews | server.ts |
| PATCH | /rest/products/reviews | server.ts |
| POST | /rest/products/reviews | server.ts |
| GET | /rest/products/search | server.ts |
| GET | /rest/repeat-notification | server.ts |
| GET | /rest/saveLoginIp | server.ts |
| GET | /rest/track-order/:id | server.ts |
| GET | /rest/user/authentication-details | server.ts |
| GET | /rest/user/change-password | server.ts |
| POST | /rest/user/data-export | server.ts |
| POST | /rest/user/data-export | server.ts |
| POST | /rest/user/login | server.ts |
| POST | /rest/user/reset-password | server.ts |
| GET | /rest/user/security-question | server.ts |
| GET | /rest/user/whoami | server.ts |
| GET | /rest/wallet/balance | server.ts |
| PUT | /rest/wallet/balance | server.ts |
| GET | /rest/web3/nftMintListen | server.ts |
| GET | /rest/web3/nftUnlocked | server.ts |
| POST | /rest/web3/submitKey | server.ts |
| POST | /rest/web3/walletExploitAddress | server.ts |
| POST | /rest/web3/walletNFTVerify | server.ts |
| GET | /snippets/:challenge | server.ts |
| POST | /snippets/fixes | server.ts |
| GET | /snippets/fixes/:key | server.ts |
| POST | /snippets/verdict | server.ts |
| GET | /the/devs/are/so/funny/they/hid/an/easter/egg/within/the/easter/egg | server.ts |
| GET | /this/page/is/hidden/behind/an/incredibly/high/paywall/that/could/only/be/unlocked/by/sending/1btc/to/us | server.ts |
| GET | /video | server.ts |
| GET | /we/may/also/instruct/you/to/refuse/all/reasonably/necessary/responsibility | server.ts |

## Seguranca e STRIDE
| Categoria | Observação |
|:--------- |:----------|
| Spoofing | (sem achados) |
| Tampering | Possível SQL Injection |
| Repudiation | (sem achados) |
| Information Disclosure | Segredos em código |
| Information Disclosure | XSS via HTML cru/innerHTML |
| Denial of Service | (sem achados) |
| Elevation of Privilege | (sem achados) |

### Evidencias
| Tipo | Arquivo:linha | Trecho |
|------|---------------|--------|
| jwt_usage | package.json:135 | 'express-jwt': '0.1.3', |
| jwt_usage | package.json:206 | '@types/express-jwt': '^6.0.4', |
| jwt_usage | server.ts:346 | /* Checks on JWT in Authorization header */ // vuln-code-snippet hide-line |
| sql_injection | datacreator.ts:106 | logger.error(`Could not insert Challenge ${name}: ${utils.getErrorMessage(err)}`) |
| sql_injection | datacreator.ts:136 | logger.error(`Could not insert User ${key}: ${utils.getErrorMessage(err)}`) |
| sql_injection | datacreator.ts:170 | logger.error(`Could not insert Delivery Method: ${utils.getErrorMessage(err)}`) |
| sql_injection | datacreator.ts:211 | logger.error(`Could not perform soft delete for the user ${userId}: ${utils.getErrorMes... |
| sql_injection | datacreator.ts:217 | logger.error(`Could not perform soft delete for the product ${productId}: ${utils.getEr... |
| sql_injection | datacreator.ts:329 | christmasChallengeProduct.deletedDate = '2014-12-27 00:00:00.000 +00:00' |
| sql_injection | datacreator.ts:337 | pastebinLeakChallengeProduct.deletedDate = '2019-02-1 00:00:00.000 +00:00' |
| sql_injection | datacreator.ts:361 | logger.error(`Could not insert Product ${product.name}: ${utils.getErrorMessage(err)}`) |
| sql_injection | datacreator.ts:398 | logger.error(`Could not insert Product Review ${text}: ${utils.getErrorMessage(err)}`) |
| sql_injection | datacreator.ts:431 | logger.error(`Could not insert Basket for UserId ${basket.UserId}: ${utils.getErrorMess... |
| sql_injection | datacreator.ts:484 | logger.error(`Could not insert BasketItem for BasketId ${basketItem.BasketId}: ${utils.... |
| sql_injection | datacreator.ts:518 | logger.error(`Could not insert Feedback ${authoredComment} mapped to UserId ${UserId}: ... |
| sql_injection | datacreator.ts:527 | logger.error(`Could not insert Complaint: ${utils.getErrorMessage(err)}`) |
| sql_injection | datacreator.ts:610 | logger.error(`Could not insert Recycling Model: ${utils.getErrorMessage(err)}`) |
| sql_injection | datacreator.ts:622 | logger.error(`Could not insert SecurityQuestion ${question}: ${utils.getErrorMessage(er... |
| sql_injection | datacreator.ts:630 | logger.error(`Could not insert SecurityAnswer ${answer} mapped to UserId ${UserId}: ${u... |
| sql_injection | datacreator.ts:727 | logger.error(`Could not insert Order ${orderId}: ${utils.getErrorMessage(err)}`) |
| jwt_usage | package.json:47 | 'jwt-decode': '^2.2.0', |
| jwt_usage | package.json:73 | '@types/jwt-decode': '^2.2.1', |
| jwt_usage | insecurity.ts:10 | import expressJwt from 'express-jwt' |
| jwt_usage | insecurity.ts:11 | import jwt from 'jsonwebtoken' |
| jwt_usage | insecurity.ts:22 | export const publicKey = fs ? fs.readFileSync('encryptionkeys/jwt.pub', 'utf8') : 'plac... |
| jwt_usage | insecurity.ts:56 | export const authorize = (user = {}) => jwt.sign(user, privateKey, { expiresIn: '6h', a... |
| sql_injection | insecurity.ts:153 | return hmac.update(email + roles.deluxe).digest('hex') |
| jwt_usage | insecurity.ts:191 | jwt.verify(token, publicKey, (err: Error \| null, decoded: any) => { |
| jwt_usage | chatbot.ts:10 | import jwt, { type JwtPayload, type VerifyErrors } from 'jsonwebtoken' |
| jwt_usage | chatbot.ts:239 | jwt.verify(token, security.publicKey, (err: VerifyErrors \| null, decoded: JwtPayload \| ... |
| secret | login.ts:34 | models.sequelize.query(`SELECT * FROM Users WHERE email = '${req.body.email \|\| ''}' AND... |
| sql_injection | login.ts:34 | models.sequelize.query(`SELECT * FROM Users WHERE email = '${req.body.email \|\| ''}' AND... |
| sql_injection | metrics.ts:225 | logger.warn('Error during metrics update loop: + ' + utils.getErrorMessage(e)) |
| sql_injection | profileImageFileUpload.ts:51 | await user.update({ profileImage: `assets/public/images/uploads/${loggedInUser.data.id}... |
| sql_injection | profileImageUrlUpload.ts:31 | await UserModel.findByPk(loggedInUser.data.id).then(async (user: UserModel \| null) => {... |
| sql_injection | search.ts:23 | models.sequelize.query(`SELECT * FROM Products WHERE ((name LIKE '%${criteria}%' OR des... |
| jwt_usage | verify.ts:8 | import jwt from 'jsonwebtoken' |
| jwt_usage | verify.ts:111 | const decoded = jws.decode(token) ? jwt.decode(token) : null |
| jwt_usage | verify.ts:117 | jwt.verify(token, security.publicKey, (err: jwt.VerifyErrors \| null) => { |
| jwt_usage | verify.ts:241 | { [Op.like]: '%express-jwt%' }, |
| sql_injection | vulnCodeFixes.ts:82 | const selectedFixInfo = codingChallengeInfos?.fixes.find(({ id }: { id: number }) => id... |
| jwt_usage | app.guard.ts:7 | import * as jwtDecode from 'jwt-decode' |
| xss_raw_html | index.ts:122 | textBox.innerHTML = snarkdown(hint.text) |
| xss_raw_html | index.ts:138 | cancelButton.innerHTML = '<div>&times;</div>' |
| jwt_usage | helpers.ts:6 | import jwtDecode from 'jwt-decode' |
| sql_injection | helpers.ts:111 | console.warn(`Could not find Element with selector '${elementSelector}'`) |
| xss_raw_html | helpers.ts:127 | if (element && element.innerHTML === value) { |
| xss_raw_html | dat.gui.min.js:1 | var dat=dat\|\|{};dat.gui=dat.gui\|\|{};dat.utils=dat.utils\|\|{};dat.controllers=dat.control... |
| sql_injection | dat.gui.min.js:8 | a?'auto':'none',c.unselectable=a?'on':'off')},makeFullscreen:function(c,a,d){e.isUndefi... |
| xss_raw_html | dat.gui.min.js:13 | dat.controllers.OptionController=function(e,a,b){var d=function(f,c,e){d.superclass.cal... |
| xss_raw_html | dat.gui.min.js:23 | dat.controllers.FunctionController=function(e,a,b){var d=function(b,c,e){d.superclass.c... |
| xss_raw_html | dat.gui.min.js:33 | dat.GUI=dat.gui.GUI=function(e,a,b,d,f,c,p,k,l,q,n,r,y,g,h){function t(a,c,b,e){if(void... |
| xss_raw_html | dat.gui.min.js:35 | {before:b.__li.nextElementSibling,factoryArgs:[d]})},name:function(a){b.__li.firstEleme... |
| xss_raw_html | dat.gui.min.js:39 | a.__ul.firstChild);g.addClass(b,'save-row');var d=document.createElement('span');d.inne... |
| xss_raw_html | dat.gui.min.js:40 | a.load.remembered?h.each(a.load.remembered,function(b,d){E(a,d,d==a.preset)}):E(a,z,!1)... |
| sql_injection | dat.gui.min.js:40 | a.load.remembered?h.each(a.load.remembered,function(b,d){E(a,d,d==a.preset)}):E(a,z,!1)... |
| xss_raw_html | dat.gui.min.js:41 | localStorage.getItem(document.location.href+'.isLocal')&&b.setAttribute('checked','chec... |
| sql_injection | dat.gui.min.js:43 | 'mouseup',c)}a.__resize_handle=document.createElement('div');h.extend(a.__resize_handle... |
| xss_raw_html | dat.gui.min.js:44 | function B(a,b){var d={};h.each(a.__rememberedObjects,function(c,e){var f={};h.each(a._... |
| sql_injection | dat.gui.min.js:44 | function B(a,b){var d={};h.each(a.__rememberedObjects,function(c,e){var f={};h.each(a._... |
| sql_injection | dat.gui.min.js:45 | r(function(){G(a)});h.each(a,function(a){a.updateDisplay()})}e.inject(b);var z='Default... |
| sql_injection | dat.gui.min.js:47 | (a.scrollable=!0);var e=w&&'true'===localStorage.getItem(document.location.href+'.isLoc... |
| xss_raw_html | dat.gui.min.js:48 | b);c.revert()}},width:{get:function(){return a.width},set:function(b){a.width=b;F(c,b)}... |
| xss_raw_html | dat.gui.min.js:49 | ((e=a)?g.bind(window,'unload',b):g.unbind(window,'unload',b),localStorage.setItem(docum... |
| sql_injection | dat.gui.min.js:49 | ((e=a)?g.bind(window,'unload',b):g.unbind(window,'unload',b),localStorage.setItem(docum... |
| xss_raw_html | dat.gui.min.js:55 | b-20+'px'):(g.removeClass(a.domElement,m.CLASS_TOO_TALL),a.__ul.style.height='auto')}a.... |
| sql_injection | dat.gui.min.js:59 | '.dg {\n  /** Clear list styles */\n  /* Auto-place container */\n  /* Auto-placed GUI'... |
| xss_raw_html | stats.min.js:3 | i.innerHTML='FPS';a.appendChild(i);var c=document.createElement('div');c.id='fpsGraph';... |
| xss_raw_html | stats.min.js:4 | k.id='msText';k.style.cssText='color:#0f0;font-family:Helvetica,Arial,sans-serif;font-s... |
| xss_raw_html | three.js:11354 | e.innerHTML = 'Loading ...'; |
| xss_raw_html | three.js:11375 | this.statusDomElement.innerHTML = message; |
| jwt_usage | last-login-ip.component.ts:8 | import * as jwtDecode from 'jwt-decode' |
| secret | login.component.ts:53 | public testingPassword = 'IamUsedForTesting' |
| sql_injection | address.service.ts:39 | return this.http.delete(`${this.host}/${id}`).pipe(map((response: any) => response.data... |
| sql_injection | basket.service.ts:41 | return this.http.delete(`${this.host}/${id}`).pipe(map((response: any) => response.data... |
| sql_injection | feedback.service.ts:31 | return this.http.delete(`${this.host}/${id}`).pipe(map((response: any) => response.data... |
| sql_injection | payment.service.ts:34 | return this.http.delete(`${this.host}/${id}`).pipe(map((response: any) => response.data... |
| sql_injection | dbSchemaChallenge_1.ts:5 | models.sequelize.query('SELECT * FROM Products WHERE ((name LIKE '%'+criteria+'%' OR de... |
| sql_injection | dbSchemaChallenge_3.ts:11 | models.sequelize.query(`SELECT * FROM Products WHERE ((name LIKE '%${criteria}%' OR des... |
| secret | loginAdminChallenge_1.ts:20 | models.sequelize.query(`SELECT * FROM Users WHERE email = '${req.body.email \|\| ''}' AND... |
| sql_injection | loginAdminChallenge_1.ts:20 | models.sequelize.query(`SELECT * FROM Users WHERE email = '${req.body.email \|\| ''}' AND... |
| secret | loginAdminChallenge_2.ts:17 | models.sequelize.query(`SELECT * FROM Users WHERE email = $1 AND password = '${security... |
| sql_injection | loginAdminChallenge_2.ts:17 | models.sequelize.query(`SELECT * FROM Users WHERE email = $1 AND password = '${security... |
| secret | loginBenderChallenge_1.ts:20 | models.sequelize.query(`SELECT * FROM Users WHERE email = '${req.body.email \|\| ''}' AND... |
| sql_injection | loginBenderChallenge_1.ts:20 | models.sequelize.query(`SELECT * FROM Users WHERE email = '${req.body.email \|\| ''}' AND... |
| secret | loginBenderChallenge_3.ts:17 | models.sequelize.query(`SELECT * FROM Users WHERE email = :mail AND password = '${secur... |
| sql_injection | loginBenderChallenge_3.ts:17 | models.sequelize.query(`SELECT * FROM Users WHERE email = :mail AND password = '${secur... |
| secret | loginBenderChallenge_4.ts:17 | models.sequelize.query(`SELECT * FROM Users WHERE email = '${req.body.email \|\| ''}' AND... |
| sql_injection | loginBenderChallenge_4.ts:17 | models.sequelize.query(`SELECT * FROM Users WHERE email = '${req.body.email \|\| ''}' AND... |
| secret | loginJimChallenge_2.ts:17 | models.sequelize.query(`SELECT * FROM Users WHERE email = '${req.body.email \|\| ''}' AND... |
| sql_injection | loginJimChallenge_2.ts:17 | models.sequelize.query(`SELECT * FROM Users WHERE email = '${req.body.email \|\| ''}' AND... |
| secret | loginJimChallenge_4.ts:20 | models.sequelize.query(`SELECT * FROM Users WHERE email = '${req.body.email \|\| ''}' AND... |
| sql_injection | loginJimChallenge_4.ts:20 | models.sequelize.query(`SELECT * FROM Users WHERE email = '${req.body.email \|\| ''}' AND... |
| sql_injection | unionSqlInjectionChallenge_1.ts:6 | models.sequelize.query(`SELECT * FROM Products WHERE ((name LIKE '%${criteria}%' OR des... |
| sql_injection | unionSqlInjectionChallenge_3.ts:10 | models.sequelize.query(`SELECT * FROM Products WHERE ((name LIKE '%${criteria}%' OR des... |
| semgrep:javascript.audit.detect-replaceall-sanitization.detect-replaceall-sanitization | restfulXssChallenge_2.ts:59 | Detected a call to `replaceAll()` in an attempt to HTML escape the string `tableData[i]... |
| semgrep:javascript.sequelize.security.audit.sequelize-injection-express.express-sequelize-injection | dbSchemaChallenge_1.ts:5 | Detected a sequelize statement that is tainted by user-input. This could lead to SQL in... |
| semgrep:javascript.sequelize.security.audit.seque‌​lize-injection-express.express-sequelize-injection | dbSchemaChallenge_3.ts:11 | Detected a sequelize statement that is tainted by user-input. This could lead to SQL in... |
| semgrep:javascript.sequelize.security.audit.sequelize-injection-express.express-sequelize-injection | unionSqlInjectionChallenge_1.ts:6 | Detected a sequelize statement that is tainted by user-input. This could lead to SQL in... |
| semgrep:javascript.sequelize.security.audit.sequelize-injection-express.express-sequelize-injection | unionSqlInjectionChallenge_3.ts:10 | Detected a sequelize statement that is tainted by user-input. This could lead to SQL in... |
| semgrep:generic.secrets.security.detected-generic-secret.detected-generic-secret | users.yml:150 | Generic Secret detected |
| semgrep:javascript.lang.security.audit.prototype-pollution.prototype-pollution-loop.prototype-pollution-loop | helpers.ts:38 | Possibility of prototype polluting function detected. By adding or modifying attributes... |
| semgrep:javascript.browser.security.insecure-document-method.insecure-document-method | index.ts:122 | User controlled data in methods like `innerHTML`, `outerHTML` or `document.write` is an... |
| semgrep:javascript.lang.security.audit.hardcoded-hmac-key.hardcoded-hmac-key | insecurity.ts:44 | Detected a hardcoded hmac key. Avoid hardcoding secrets and consider using an alternate... |
| semgrep:javascript.express.security.audit.express-detect-notevil-usage.express-detect-notevil-usage | b2bOrder.ts:23 | Detected usage of the `notevil` package, which is unmaintained and has vulnerabilities.... |
| semgrep:javascript.jsonwebtoken.security.jwt-hardcode.hardcoded-jwt-secret | insecurity.ts:56 | A hard-coded credential was detected. It is not recommended to store credentials in sou... |
| semgrep:javascript.express.security.injection.raw-html-format.raw-html-format | chatbot.ts:197 | User data flows into the host portion of this manually-constructed HTML. This can intro... |
| semgrep:javascript.express.security.audit.express-res-sendfile.express-res-sendfile | fileServer.ts:33 | The application processes user-input, this is passed to res.sendFile which can allow an... |
| semgrep:javascript.express.security.audit.express-libxml-vm-noent.express-libxml-vm-noent | fileUpload.ts:83 | Detected use of parseXml() function with the `noent` field set to `true`. This can lead... |
| semgrep:javascript.express.security.audit.express-res-sendfile.express-res-sendfile | keyServer.ts:14 | The application processes user-input, this is passed to res.sendFile which can allow an... |
| semgrep:javascript.lang.security.audit.code-string-concat.code-string-concat | userProfile.ts:62 | Found data from an Express or Next web request flowing to `eval`. If this data is user-... |
| semgrep:javascript.sequelize.security.audit.sequelize-injection-express.express-sequelize-injection | search.ts:23 | Detected a sequelize statement that is tainted by user-input. This could lead to SQL in... |
| semgrep:javascript.lang.security.audit.unsafe-formatstring.unsafe-formatstring | server.ts:154 | Detected string concatenation with a non-literal variable in a util.format / console.lo... |
| semgrep:javascript.express.security.audit.xss.pug.explicit-unescape.template-explicit-unescape | promotionVideo.pug:79 | Detected an explicit unescape in a Pug template, using either '!=' or '!{...}'. If exte... |

## Reducao de FP
| Estagio | Evidencias | Reducao vs Raw |
|:------- | ---------:| --------------:|
| Bruto (scanner) | 41 | - |
| Após LLM | 19 | 53.7% |