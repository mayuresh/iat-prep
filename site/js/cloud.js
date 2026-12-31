// Google sign-in, and each person's results in Firestore under users/{their id}/attempts.
// The past papers are in pastPapers/{year}; only the owner can change them.
// firestore.rules decides who can read what; nothing here is a security check.
import { initializeApp } from 'https://www.gstatic.com/firebasejs/13.5.1/firebase-app.js';
import {
  getAuth, onAuthStateChanged, signInWithPopup, signOut, GoogleAuthProvider,
} from 'https://www.gstatic.com/firebasejs/13.5.1/firebase-auth.js';
import {
  getFirestore, collection, doc, getDoc, getDocs, setDoc,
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

const marksOf = (userId) => doc(db, 'users', userId, 'state', 'readiness');

/** Topics marked as incomplete: { sectionId: time }. */
export const fetchMarks = async (userId) => (await getDoc(marksOf(userId))).data()?.incomplete ?? {};
export const uploadMarks = (userId, incomplete) => setDoc(marksOf(userId), { incomplete });

const pastIndex = doc(db, 'pastPapers', 'index');

/** { version, years } of the stored papers, or null when there are none. */
const readIndex = async () => (await getDoc(pastIndex)).data() ?? null;

export const pastVersion = async () => (await readIndex())?.version ?? null;

export async function fetchPastPapers() {
  const { years } = await readIndex();
  const papers = await Promise.all(years.map((year) => getDoc(doc(db, 'pastPapers', String(year)))));
  return papers.flatMap((paper) => JSON.parse(paper.data().questions));
}

/** Stores one document per year, and the index last so that nobody sees half an update. */
export async function storePastPapers(questions) {
  const years = [...new Set(questions.map((q) => q.year))];
  await Promise.all(years.map((year) => setDoc(doc(db, 'pastPapers', String(year)),
    { questions: JSON.stringify(questions.filter((q) => q.year === year)) })));
  await setDoc(pastIndex, { version: String(Date.now()), years });
}

/** The owner is named in settings/owner, which is created by hand in the Firebase console. */
export async function isOwner(userId) {
  try {
    return (await getDoc(doc(db, 'settings', 'owner'))).data()?.uid === userId;
  } catch {
    return false; // everyone else is refused
  }
}
