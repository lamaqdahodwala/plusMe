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
		organization: '@rutgerssalsa',
		link: 'https://www.instagram.com/p/CzRutgersSalsa04/',
		caption: `💃 Salsa Night is back! Join the Rutgers Salsa Club this Saturday at 8:00 PM in the Livingston Student Center MPR for a night of dancing, live music, and food. Free beginner lesson from 8:00–8:30 PM, then open dancing until midnight. No partner needed — bring your friends!

#RutgersSalsa #SalsaNight #RutgersSocial`
	},
	{
		organization: '@rutgerscab',
		link: 'https://www.instagram.com/p/CzRutgersCAB05/',
		caption: `✨ CAB's Spring Formal is this Friday from 8:00 PM to 12:00 AM at the Hyatt Regency New Brunswick. Live DJ, dancing, dessert bar, and a photo booth. Semi-formal attire encouraged. Tickets at the link in our bio — see you on the dance floor!

#RutgersCAB #SpringFormal #RutgersAfterDark`
	},
	{
		organization: '@rufootball',
		link: 'https://www.instagram.com/p/CzRutgersFootball06/',
		caption: `🏈 Homecoming is here! Rutgers Football takes on Penn State this Saturday at 3:30 PM at SHI Stadium. Gates open at 1:30 PM — come early for the tailgate and wear scarlet. Student tickets are available at the link in our bio. Let's pack the stadium!

#RutgersFootball #Homecoming #RU`
	},
	{
		organization: '@rutgersmbb',
		link: 'https://www.instagram.com/p/CzRutgersMBB07/',
		caption: `🏀 Men's Basketball is back at Jersey Mike's Arena! Rutgers hosts Michigan this Wednesday at 7:00 PM. Doors open at 5:30 PM. The student section fills up fast — arrive early and bring the noise. Tickets at the link in our bio.

#RutgersMBB #Basketball #RUGameDay`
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
