const channelNav = document.querySelector('.channel-nav');
const addChannelButton = document.querySelector('.add-channel');
const addChannelIconButton = document.querySelector('.tiny-btn');
const channelCount = document.querySelector('.nav-label b');
const title = document.querySelector('.title-line h1');
const channelId = document.querySelector('.topbar p strong, .topbar p .channel-link');
const targetName = document.querySelector('.target-card strong');
const targetHandle = document.querySelector('.target-card small');
const targetIcon = document.querySelector('.target-card .channel-icon');
const message = document.querySelector('#message');
const sendButton = document.querySelector('.send-button');
const silentCheckbox = document.querySelector('#silent');
const scheduleCheckbox = document.querySelector('#schedule');
const scheduleDate = document.querySelector('#schedule-date');
const scheduleTime = document.querySelector('#schedule-time');
const mediaFile = document.querySelector('#media-file');
const dropzone = document.querySelector('.dropzone');
const fileLabel = document.querySelector('.file-label');
const infoBanner = document.querySelector('.info-banner');
const subscriberCount = document.querySelector('#subscriber-count');
const subscriberNote = document.querySelector('#subscriber-note');
const liveSubscriberLabel = document.querySelector('.live-subscriber-label');
const chartCurrentCount = document.querySelector('#chart-current-count');
const openChannelButton = document.querySelector('.actions .primary.small');
const sentCount = document.querySelector('#sent-count');
const sentNote = document.querySelector('#sent-note');
const channelChatId = document.querySelector('#channel-chat-id');
const channelNote = document.querySelector('#channel-note');
const botStatus = document.querySelector('#bot-status');
const botNote = document.querySelector('#bot-note');
const recentPostsBody = document.querySelector('#recent-posts-body');

const iconStyles = [
  { className: 'blue', icon: '✈' },
  { className: 'green', icon: '↗' },
  { className: 'amber', icon: 'ϟ' },
  { className: 'indigo', icon: '▣' },
  { className: 'cyan', icon: '◧' },
  { className: 'violet', icon: '♫' }
];

function formatNumber(value) {
  const number = Number(value);
  if (!Number.isFinite(number)) return '-';
  return new Intl.NumberFormat('tr-TR').format(number);
}

function setChannelLink(url) {
  if (!url) return;
  if (channelId && channelId.tagName === 'A') {
    channelId.href = url;
    channelId.textContent = url;
  }
  if (targetHandle) targetHandle.textContent = url;
  if (openChannelButton) openChannelButton.href = url;
  const activeChannel = document.querySelector('.channel-item.active');
  if (activeChannel) activeChannel.dataset.handle = url;
}

async function loadChannelStats() {
  if (window.location.protocol === 'file:') {
    if (subscriberCount) subscriberCount.textContent = 'Sunucu gerekli';
    if (subscriberNote) subscriberNote.textContent = 'paneli-baslat.bat ile aç';
    if (liveSubscriberLabel) liveSubscriberLabel.textContent = 'Canlı veri için paneli başlat';
    return;
  }

  try {
    const response = await fetch('/api/channel-stats');
    const result = await response.json();

    if (!response.ok || !result.ok) {
      throw new Error(result.message || 'Abone sayısı alınamadı.');
    }

    const countText = formatNumber(result.subscriberCount);
    if (subscriberCount) subscriberCount.textContent = countText;
    if (subscriberNote) subscriberNote.textContent = 'Telegram canlı veri';
    if (liveSubscriberLabel) liveSubscriberLabel.textContent = `${countText} abone`;
    if (chartCurrentCount) chartCurrentCount.textContent = countText;
    if (sentCount) sentCount.textContent = formatNumber(result.sentMessageCount);
    if (sentNote) sentNote.textContent = 'Panel kaydı';
    if (channelChatId) channelChatId.textContent = result.chatId || '-';
    if (channelNote) channelNote.textContent = 'Telegram canlı veri';
    if (botStatus) botStatus.textContent = result.botOk ? 'Aktif' : 'Hata';
    if (botNote) botNote.textContent = result.botUsername ? '@' + result.botUsername : 'Telegram doğrulandı';

    if (result.title) {
      title.textContent = result.title;
      targetName.textContent = result.title;
      const activeName = document.querySelector('.channel-item.active strong');
      if (activeName) activeName.textContent = result.title;
    }
    setChannelLink(result.channelUrl);
    setNotice('Abone sayısı Telegramdan güncellendi.', 'success');
  } catch (error) {
    if (subscriberCount) subscriberCount.textContent = '-';
    if (subscriberNote) subscriberNote.textContent = 'Abone sayısı alınamadı';
    if (liveSubscriberLabel) liveSubscriberLabel.textContent = 'Abone sayısı alınamadı';
    if (sentCount) sentCount.textContent = '-';
    if (channelChatId) channelChatId.textContent = '-';
    if (botStatus) botStatus.textContent = 'Hata';
    setNotice(error.message || 'Telegram verisi alınamadı.', 'error');
  }
}

function escapeHtml(value) {
  return String(value ?? '')
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;')
    .replace(/"/g, '&quot;')
    .replace(/'/g, '&#39;');
}

function formatPostNumber(value) {
  if (value === null || value === undefined || value === '' || value === '-') return '-';
  return formatNumber(value);
}

async function loadRecentPosts() {
  if (!recentPostsBody) return;

  if (window.location.protocol === 'file:') {
    recentPostsBody.innerHTML = '<tr><td colspan="4">Gerçek veriler için paneli sunucu ile açın.</td></tr>';
    return;
  }

  try {
    const response = await fetch('/api/recent-posts');
    const result = await response.json();
    const posts = Array.isArray(result.posts) ? result.posts : [];

    if (!posts.length) {
      recentPostsBody.innerHTML = '<tr><td colspan="4">Henüz gönderi yok. Telethon girişi yapılmadıysa TELETHON-GIRIS-YAP.bat çalıştırın.</td></tr>';
      return;
    }

    recentPostsBody.innerHTML = posts.map((post) => {
      const text = escapeHtml(post.text || 'Medya gönderisi');
      const type = escapeHtml(post.type || '');
      const views = formatPostNumber(post.views);
      const forwards = formatPostNumber(post.forwards);
      return `<tr>
        <td><span class="doc-icon"></span>${text}<br><small>${type}</small></td>
        <td>${escapeHtml(post.date || '-')}</td>
        <td>${views}</td>
        <td class="good">${forwards === '-' ? '-' : forwards + ' iletme'}</td>
      </tr>`;
    }).join('');
  } catch (error) {
    recentPostsBody.innerHTML = '<tr><td colspan="4">Son gönderiler alınamadı.</td></tr>';
  }
}

function slugifyChannelName(name) {
  return '@' + name
    .toLocaleLowerCase('tr-TR')
    .replaceAll('ı', 'i')
    .replaceAll('ğ', 'g')
    .replaceAll('ü', 'u')
    .replaceAll('ş', 's')
    .replaceAll('ö', 'o')
    .replaceAll('ç', 'c')
    .replace(/[^a-z0-9]+/g, '');
}

function setNotice(text, type = 'info') {
  infoBanner.textContent = text;
  infoBanner.dataset.type = type;
}

function selectChannel(button) {
  document.querySelectorAll('.channel-item').forEach((item) => item.classList.remove('active'));
  button.classList.add('active');

  const name = button.querySelector('strong').textContent;
  const handle = button.dataset.handle || slugifyChannelName(name);
  const icon = button.querySelector('.channel-icon');

  title.textContent = name;
  channelId.textContent = handle;
  if (channelId.tagName === 'A') channelId.href = handle.startsWith('http') ? handle : '#';
  targetName.textContent = name;
  targetHandle.textContent = handle;
  targetIcon.className = icon.className;
  targetIcon.textContent = icon.textContent;
}

function createChannel(name) {
  const cleanName = name.trim();
  if (!cleanName) return;

  const existing = [...document.querySelectorAll('.channel-item strong')]
    .some((item) => item.textContent.toLocaleLowerCase('tr-TR') === cleanName.toLocaleLowerCase('tr-TR'));

  if (existing) {
    alert('Bu kanal zaten listede var.');
    return;
  }

  const style = iconStyles[document.querySelectorAll('.channel-item').length % iconStyles.length];
  const button = document.createElement('button');
  button.className = 'channel-item';
  button.dataset.handle = slugifyChannelName(cleanName);
  button.innerHTML = `<span class="channel-icon ${style.className}">${style.icon}</span><span><strong></strong><small>0 abone</small></span>`;
  button.querySelector('strong').textContent = cleanName;

  channelNav.insertBefore(button, addChannelButton);
  channelCount.textContent = String(document.querySelectorAll('.channel-item').length);
  selectChannel(button);
}

function askAndAddChannel() {
  const name = prompt('Yeni kanal adı');
  if (name !== null) createChannel(name);
}

function updateFileLabel() {
  if (!mediaFile || !fileLabel) return;
  const file = mediaFile.files && mediaFile.files[0];
  fileLabel.textContent = file ? file.name : 'Fotoğraf, video, gif veya dosya';
  if (dropzone) dropzone.classList.toggle('has-file', Boolean(file));
  sendButton.classList.toggle('ready', message.value.trim().length > 0 || Boolean(file));
}


function pad2(value) {
  return String(value).padStart(2, '0');
}

function setDefaultScheduleTime() {
  if (!scheduleDate || !scheduleTime) return;
  const now = new Date();
  now.setMinutes(now.getMinutes() + 10);
  scheduleDate.value = `${now.getFullYear()}-${pad2(now.getMonth() + 1)}-${pad2(now.getDate())}`;
  scheduleTime.value = `${pad2(now.getHours())}:${pad2(now.getMinutes())}`;
}

function getScheduledAt() {
  if (!scheduleCheckbox || !scheduleCheckbox.checked) return '';
  if (!scheduleDate.value || !scheduleTime.value) {
    throw new Error('Zamanlama için tarih ve saat seçin.');
  }
  const scheduled = new Date(`${scheduleDate.value}T${scheduleTime.value}:00`);
  if (Number.isNaN(scheduled.getTime())) {
    throw new Error('Zamanlama tarihi/saatı geçersiz.');
  }
  if (scheduled.getTime() <= Date.now()) {
    throw new Error('Zamanlama ileri bir tarih/saat olmalı.');
  }
  return `${scheduleDate.value}T${scheduleTime.value}:00`;
}

async function sendTelegramMessage() {
  const text = message.value.trim();
  const hasFile = mediaFile && mediaFile.files && mediaFile.files.length > 0;

  if (!text && !hasFile) {
    setNotice('Mesaj yazın veya medya dosyası seçin.', 'error');
    message.focus();
    return;
  }

  if (window.location.protocol === 'file:') {
    setNotice('Gerçek gönderim için paneli paneli-baslat.bat ile açmalısınız.', 'error');
    return;
  }

  let scheduledAt = '';
  try {
    scheduledAt = getScheduledAt();
  } catch (error) {
    setNotice(error.message, 'error');
    return;
  }

  const originalText = sendButton.textContent;
  sendButton.disabled = true;
  sendButton.textContent = 'Gönderiliyor...';
  setNotice(scheduledAt ? 'Gönderi zamanlanıyor...' : 'Gönderi KodKasam kanalına gönderiliyor...', 'info');

  const formData = new FormData();
  formData.append('text', text);
  formData.append('silent', silentCheckbox.checked ? 'true' : 'false');
  if (scheduledAt) formData.append('scheduled_at', scheduledAt);
  if (hasFile) formData.append('media', mediaFile.files[0]);

  try {
    const response = await fetch('/api/send-message', {
      method: 'POST',
      body: formData
    });
    const result = await response.json();

    if (!response.ok || !result.ok) {
      throw new Error(result.message || 'Gönderi gönderilemedi.');
    }

    setNotice(result.scheduled ? result.message : 'Gönderi KodKasam kanalına gönderildi.', 'success');
    loadChannelStats();
    loadRecentPosts();
    message.value = '';
    if (mediaFile) mediaFile.value = '';
    updateFileLabel();
    sendButton.classList.remove('ready');
  } catch (error) {
    setNotice(error.message || 'Gönderi gönderilemedi.', 'error');
  } finally {
    sendButton.disabled = false;
    sendButton.textContent = originalText;
  }
}

channelNav.addEventListener('click', (event) => {
  const channelButton = event.target.closest('.channel-item');
  if (!channelButton) return;
  selectChannel(channelButton);
});

addChannelButton.addEventListener('click', askAndAddChannel);
addChannelIconButton.addEventListener('click', askAndAddChannel);

message.addEventListener('input', updateFileLabel);

if (dropzone && mediaFile) {
  mediaFile.addEventListener('change', updateFileLabel);

  dropzone.addEventListener('dragover', (event) => {
    event.preventDefault();
    dropzone.classList.add('drag-over');
  });

  dropzone.addEventListener('dragleave', () => {
    dropzone.classList.remove('drag-over');
  });

  dropzone.addEventListener('drop', (event) => {
    event.preventDefault();
    dropzone.classList.remove('drag-over');
    if (event.dataTransfer.files.length > 0) {
      try {
        mediaFile.files = event.dataTransfer.files;
      } catch (error) {
        setNotice('Sürükle-bırak desteklenmedi. Dosya seç butonunu kullanın.', 'error');
      }
      updateFileLabel();
    }
  });
}

sendButton.addEventListener('click', sendTelegramMessage);
if (scheduleCheckbox) scheduleCheckbox.addEventListener('change', () => { if (scheduleCheckbox.checked) setDefaultScheduleTime(); });
setDefaultScheduleTime();
loadChannelStats();
loadRecentPosts();



