// Per-source editorial questions. The final column is a supporting page
// in the course snapshot, used to verify that the prompt is retrievable.
export const sources = {
  Wireshark: ['wireshark.org','封包分析','wave'],
  'Kali Linux': ['kali.org','系統與社群','peaks'],
  Nmap: ['nmap.org','專案歷史','orbit'],
  mitmproxy: ['mitmproxy.org','網路協定','bridge'],
  Frida: ['frida.re','軟體架構','helix'],
  Metasploit: ['metasploit.com','開源協作','blocks'],
  GTFOBins: ['gtfobins.org','文件格式','type']
};
const editions = [
 ['Wireshark',[
  ['Clear 和 Apply 有什麼差別？','How do Clear and Apply differ in the Wireshark filter toolbar?', 'display filter toolbar',259],
  ['封包圖與位元組怎麼看？','Compare how the Packet Diagram pane and Packet Bytes pane display the current packet in Wireshark.','packet diagram packet bytes',280],
  ['怎麼開啟封包檔案？','How do I open a capture file in Wireshark using the File menu?','open capture files',182],
  ['顯示過濾器會改動檔案嗎？','Does filtering packets while viewing in Wireshark change the contents of a capture file?','filtering packets while viewing',403],
  ['狀態列顯示哪些資訊？','What information does the Wireshark statusbar show about packets?','wireshark statusbar packets',285]
 ]],
 ['Kali Linux',[
  ['Kali 社群有哪些參與方式？','Where and how can I contribute to the Kali Linux community?','contribute kali community',14],
  ['Kali 文件介紹了哪些主題？','What platforms are covered by the Kali Linux docs WSL ARM NetHunter?','kali docs WSL ARM NetHunter',7],
  ['如何參與文件編輯？','How can I make contributions to Kali Linux Docs documentation using GitLab?','kali docs GitLab contributions',14],
  ['社群在哪裡追蹤問題？','Where does the Kali Linux community track bugs and issues?','Kali bug tracker',14]
 ]],
 ['Nmap',[
  ['Nmap 由誰發表？','Who wrote and released Nmap in 1997 according to the authors section?','Nmap authors Fyodor 1997',677],
  ['Zenmap 支援哪些語言設定？','What does Zenmap in Your Language explain about translations on Unix-like systems?','Zenmap translations language',557],
  ['官方指南的書名是什麼？','What is the title of the official Nmap Network Scanning book?','Nmap Network Scanning official book',671],
  ['Zenmap 最初叫什麼？','What does Zenmap History say about Umit?','Zenmap History Umit',568]
 ]],
 ['mitmproxy',[
  ['三種工具的介面有何不同？','How do the user interfaces of mitmproxy, mitmweb and mitmdump differ?','mitmproxy mitmweb mitmdump interface',18],
  ['支援哪些網路協定？','Which protocols does the introduction to mitmproxy mention, including WebSockets?','mitmproxy protocols websockets',4],
  ['預設清單顯示什麼？','What does the default view of mitmproxy show as HTTP requests come in?','mitmproxy default view flows',60],
  ['HTTP 版本的支援有何差異？','How does mitmproxy describe support for HTTP/2 and HTTP/3 in its protocols documentation?','mitmproxy protocols HTTP/3',135]
 ]],
 ['Frida',[
  ['Frida 的靈感從哪裡來？','According to the history of Frida, what inspired oleavr and hsorbo to create it?','Frida history oleavr hsorbo',255],
  ['軟體體積如何隨需求改變？','What does the Frida footprint guide say about prebuilt binaries and embedded systems?','Frida footprint prebuilt embedded',238],
  ['Core API 文件如何產生？','How is the Frida Core API reference generated from GObject Introspection data?','Frida Core API reference GObject',191]
 ]],
 ['Metasploit',[
  ['問題回報與功能提案怎麼分？','How does Metasploit Bug Reporting distinguish bug reports from feature requests?','Metasploit bug reporting feature requests',253],
  ['貢獻者需遵守什麼準則？','What does the Metasploit Contributor Code of Conduct say about respect for contributors?','contributor code conduct respect',9],
  ['新手如何參與社群？','What does the Contributing to Metasploit guide suggest to new contributors?','contributing Metasploit community',514],
  ['暑期專案的提案包含什麼？','What does the 2017 Metasploit Google Summer of Code student proposal include?','Metasploit 2017 student proposal',716]
 ]],
 ['GTFOBins',[
  ['文件條目用什麼格式？','What file format does GTFOBins use for each entry in the _gtfobins folder?','GTFOBins contributing file format YAML',20],
  ['條目檔名如何命名？','How does the GTFOBins contributing guide name each YAML file in the _gtfobins folder?','GTFOBins YAML file extension',20],
  ['投稿範例在哪個資料夾？','Which folder contains example entries according to the GTFOBins contributing guide?','GTFOBins contributing folder example',20]
 ]]
];
export const questions=editions.flatMap(([source,items])=>items.map(([title,question,terms,page])=>({source,title,question,terms,page})));
