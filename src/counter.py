"""Visit counts, and the tiny privacy link in the footer. This file is identical in 10boot-website, bootcamp-website
and guides-website. Change all three together. The counts of all three sites are at https://10boot.goatcounter.com.
Paths on Bootcamp and Guides start with the host name, so they don't mix with 10boot.com's.
The "Stop counting my visits" button on https://10boot.com/privacy/ sets the nocount cookie, which all three sites
read. With it set, the path is null and GoatCounter sends nothing: https://goatcounter.com/help/js"""

HTML = '''<script>window.goatcounter={path:p=>/(^|; )nocount=1/.test(document.cookie)?null:/^(www\\.)?10boot\\.com$/.test(location.hostname)?p:location.host+p}</script>
<script data-goatcounter="https://10boot.goatcounter.com/count" async src="https://gc.zgo.at/count.js"></script>'''
FOOTER = '<p style="font-size:12px"><a href="https://10boot.com/privacy/">Privacy</a></p>'
