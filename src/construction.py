"""The red and yellow UNDER CONSTRUCTION tape above the header.
This file is identical in 10boot-website, bootcamp-website and guides-website. Change all three together."""

# Set to False, in all three repositories, to take the tape down.
UNDER_CONSTRUCTION = True

# The moving words are drawn by the CSS, so search engines and screen readers meet them once and not twelve times.
HTML = ('<div class="tape" role="note" data-nosnippet><span class="said">Under construction</span>'
        f'<div class="reel" aria-hidden="true">{"<i></i>" * 12}</div></div>\n') if UNDER_CONSTRUCTION else ''

CSS = '''
/* construction tape, from construction.py. Twelve pieces cover a 4K screen; moving by one piece makes the loop seamless. */
.tape{--piece:480px;--red:#b3120c;--gold:#ffd90f;position:relative;overflow:hidden;height:44px;background:var(--gold);border-block:4px solid var(--red);box-shadow:inset 0 2px 0 var(--ink),inset 0 -2px 0 var(--ink)}
.tape .said{position:absolute;width:1px;height:1px;overflow:hidden;clip-path:inset(50%);white-space:nowrap}
.tape .reel{display:flex;width:max-content;height:100%;animation:tape 12s steps(480) infinite}
.tape i{flex:none;width:var(--piece);display:flex;align-items:center;font:400 32px/1 "RS Bold",sans-serif;color:var(--red);white-space:nowrap}
.tape i::before{content:"";flex:none;align-self:stretch;width:112px;margin-block:2px;background:repeating-linear-gradient(-45deg,var(--red) 0 12px,var(--gold) 12px 24px)}
.tape i::after{content:"UNDER CONSTRUCTION";flex:1;text-align:center;padding-top:2px}
.tape:hover .reel{animation-play-state:paused}
@keyframes tape{to{transform:translateX(calc(-1*var(--piece)))}}
@media(max-width:700px){.tape{--piece:320px;height:36px}.tape .reel{animation-duration:8s;animation-timing-function:steps(320)}.tape i{font-size:24px}.tape i::before{width:64px}}
@media(prefers-reduced-motion:reduce){.tape .reel{animation:none}}
@media print{.tape{display:none}}
'''
