export interface SyntheticInstagramPost {
	caption: string;
	link: string;
	organization: string;
}

export const syntheticInstagramPosts: SyntheticInstagramPost[] = [
	{
		organization: '@rutgerscs',
		link: 'https://www.instagram.com/p/CzRutgersCS01/',
		caption: `🚀 Join us next Thursday at 6:30 PM in the Busch Student Center, Room 120, for our Spring Networking Night!

Meet recruiters from top tech companies, connect with fellow computer science students, and practice your elevator pitch. Refreshments will be provided. The event runs until 9:00 PM — register now at the link in our bio!

#RutgersCS #Networking #ComputerScience`
	},
	{
		organization: '@ruwics',
		link: 'https://www.instagram.com/p/CzRutgersWiCS02/',
		caption: `💡 Women in Computer Science is hosting a Tech Talk with Google software engineer Priya Raman this Friday at 5:00 PM in the CoRE Building, Room 301. She'll share how she broke into big tech and answer your questions. The talk runs for 1.5 hours. All majors welcome — snacks provided!

#RutgersWiCS #TechTalk #WomenInTech`
	},
	{
		organization: '@ruhacking',
		link: 'https://www.instagram.com/p/CzRutgersHack03/',
		caption: `🛠️ HackRU Spring Kickoff is happening this Saturday from 10:00 AM to 10:00 PM in Tillet Hall! Form a team, build a project, and compete for prizes. Beginners welcome — mentors will be on hand all day. Register at the link in our bio.

#HackRU #Hackathon #Rutgers`
	},
	{
		organization: '@ruaisociety',
		link: 'https://www.instagram.com/p/CzRutgersAI04/',
		caption: `🤖 Our next Intro to Large Language Models workshop is next Tuesday at 7:00 PM in Hill Center, Room 114. We'll cover transformers, prompting, and fine-tuning, then build a small demo together. The workshop lasts 2 hours. Bring a laptop!

#RutgersAI #MachineLearning #LLMs`
	},
	{
		organization: '@rutgerscyber',
		link: 'https://www.instagram.com/p/CzRutgersCyber05/',
		caption: `🔐 Capture the Flag Night! Join the Rutgers Cybersecurity Club next Friday at 6:00 PM in the CoRE Building, Room 101 for a beginner-friendly CTF competition. Teams of up to 4, 3 hours of challenges, and pizza included. No experience necessary — sign up at the link in our bio.

#RutgersCyber #CTF #InfoSec`
	},
	{
		organization: '@gdg_rutgers',
		link: 'https://www.instagram.com/p/CzRutgersGDG06/',
		caption: `☁️ Build with Firebase: a hands-on workshop with the Google Developer Group. Next Monday at 6:00 PM in Hill Center, Room 116. Learn authentication, Firestore, and deploying to the cloud in just 2 hours. Laptops required — register today!

#GDGRutgers #Firebase #WebDev`
	},
	{
		organization: '@rutgersacmw',
		link: 'https://www.instagram.com/p/CzRutgersACMW07/',
		caption: `📄 Resume Review & Mock Interviews with ACM-W! Next Wednesday at 7:30 PM in the Busch Student Center, Room 115. Get feedback from upperclassmen and industry mentors, and practice behavioral interviews. The session runs 2 hours. Bring a printed copy of your resume.

#ACMW #Rutgers #CareerPrep`
	},
	{
		organization: '@rutgerscareers',
		link: 'https://www.instagram.com/p/CzRutgersCareers08/',
		caption: `🎓 The Spring Tech Career Fair is here! This Thursday from 11:00 AM to 3:00 PM at the Livingston Student Center. Meet 50+ employers hiring for software engineering, data science, and IT roles. Bring your resume — the fair lasts 4 hours.

#RutgersCareers #TechFair #Internships`
	}
];

export function getRandomEvent(): SyntheticInstagramPost {
	const index = Math.floor(Math.random() * syntheticInstagramPosts.length);
	return syntheticInstagramPosts[index];
}
