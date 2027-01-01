// Voluntary Ko-fi button. Reusable: Support.init({ kofi: 'name', parent, t })
const Support = {
  init({ kofi, parent = document.body, t = s => s }) {
    const make = (tag, text) => { const e = document.createElement(tag); e.textContent = text; return e; };
    const heart = make('button', '♥');
    heart.style.cssText = 'position:fixed;inset-inline-end:1rem;bottom:calc(1rem + env(safe-area-inset-bottom,0px));width:3rem;height:3rem;padding:0;border-radius:50%';
    heart.onclick = () => {
      heart.setAttribute('aria-label', t('Support this app'));
      const d = make('dialog', '');
      d.style.cssText = 'max-width:22rem;border-radius:1rem;padding:1.25rem;text-align:center';
      d.addEventListener('close', () => d.remove());
      const yes = make('a', t('Yes'));
      yes.href = 'https://ko-fi.com/' + encodeURIComponent(kofi);
      yes.target = '_blank'; yes.rel = 'noopener';
      yes.style.cssText = 'display:inline-block;margin:.25rem;padding:.6rem 1.2rem;border-radius:2rem;border:1px solid;color:inherit;text-decoration:none';
      yes.onclick = () => d.close();
      const no = make('button', t('No'));
      no.onclick = () => d.close();
      d.append(make('p', t('I am developing and maintaining this app for free. If you think that it has given you any benefit, would you consider supporting my work on Ko-fi? If not, that’s cool too. Please enjoy the app.')), yes, no);
      document.body.append(d);
      d.showModal();
    };
    heart.setAttribute('aria-label', 'Support this app');
    parent.append(heart);
  }
};
