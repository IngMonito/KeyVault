const crypto = require('crypto');

const ALGORITMO = 'aes-256-gcm';

function obtenerClave() {
  const clave = process.env.ENCRYPTION_KEY;
  if (!clave || clave.length !== 64) {
    throw new Error('ENCRYPTION_KEY debe tener 64 caracteres hexadecimales');
  }
  return Buffer.from(clave, 'hex');
}

function cifrar(texto) {
  const iv = crypto.randomBytes(12);
  const cipher = crypto.createCipheriv(ALGORITMO, obtenerClave(), iv);
  const cifrado = Buffer.concat([cipher.update(texto, 'utf8'), cipher.final()]);
  const tag = cipher.getAuthTag();
  return `${iv.toString('hex')}:${tag.toString('hex')}:${cifrado.toString('hex')}`;
}

function descifrar(valor) {
  const partes = valor.split(':');
  if (partes.length !== 3) return valor; // dato antiguo, guardado sin cifrar
  try {
    const [iv, tag, cifrado] = partes.map(p => Buffer.from(p, 'hex'));
    const decipher = crypto.createDecipheriv(ALGORITMO, obtenerClave(), iv);
    decipher.setAuthTag(tag);
    return Buffer.concat([decipher.update(cifrado), decipher.final()]).toString('utf8');
  } catch (err) {
    return valor;
  }
}

module.exports = { cifrar, descifrar };