// Google sign-in, and each person's results in Firestore under users/{their id}/attempts.
// firestore.rules decides who can read what; nothing here is a security check.
import { initializeApp } from 'https://www.gstatic.com/firebasejs/13.5.1/firebase-app.js';
import {
  getAuth, onAuthStateChanged, signInWithPopup, signOut, GoogleAuthProvider,
} from 'https://www.gstatic.com/firebasejs/13.5.1/firebase-auth.js';
import {
  getFirestore, collection, doc, getDocs, setDoc,
} from 'https://www.gstatic.com/firebasejs/13.5.1/firebase-firestore-lite.js';
import { firebaseConfig } from './firebase-config.js';

const app = initializeApp(firebaseConfig);
export const auth = getAuth(app);
export const db = getFirestore(app);

/** Calls back with { id, name, email } now and on every change, or null when signed out. */
export const watchUser = (callback) => onAuthStateChanged(auth, (user) =>
  callback(user && { id: user.uid, name: user.displayName ?? '', email: user.email ?? '' }));

export function signIn() {
  const google = new GoogleAuthProvider();
  google.setCustomParameters({ prompt: 'select_account' }); // on a shared computer, never picks for you
  return signInWithPopup(auth, google);
}

export const leave = () => signOut(auth);

const attemptsOf = (userId) => collection(db, 'users', userId, 'attempts');

export async function fetchAttempts(userId) {
  return (await getDocs(attemptsOf(userId))).docs.map((d) => d.data());
}

export const uploadAttempt = (userId, attempt) => setDoc(doc(attemptsOf(userId), attempt.id), attempt);
