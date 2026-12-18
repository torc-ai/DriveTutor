// Written by scripts/distill_anim_data.py; do not edit by hand.
// Source run: /mnt/efs/data/AgenticDriver/agentic_driver_data/trials/adam-nov15-ablation/eval/claude_ablo11_bevturn_c5cf_claude-opus-5-5/0000_1820_2020_medium_01
export type Step = {t: number; reason: string; speed: number};
export const SNAPSHOTS = [20, 36];
export const HERO = [52, 53, 54, 55, 56, 57, 58, 59, 60, 61, 62, 63, 64, 65, 66, 67, 68, 69, 70];
export const STUDENT = [36, 37, 38, 39, 40, 41, 42, 43, 44, 45, 46, 47, 48, 49, 50, 51, 52, 53, 54, 55, 56, 57, 58, 59, 60, 61, 62, 63, 64, 65, 66, 67, 68, 69, 70, 71, 72, 73, 74, 75, 76, 77, 78, 79, 80, 81, 82, 83, 84, 85, 86, 87, 88, 89, 90, 91, 92, 93, 94, 95, 96, 97, 98, 99, 100];
export const STEPS: Record<number, Step> = {
  "20": {
    "t": 5.0,
    "reason": "I'm alongside the parked silver car on my right and the road ahead is clear, so I keep straight and only ease back toward the lane centre once I'm past it.",
    "speed": 4.4
  },
  "36": {
    "t": 9.0,
    "reason": "The road is clear and the right-hand side road opens about 18-20 m ahead, so I keep to the right half of the lane, slow to turning speed, and head for the start of the bend.",
    "speed": 4.2
  },
  "52": {
    "t": 13.0,
    "reason": "The side road to the right opens just past the grass corner about 10 m ahead and no vehicles are around, so I keep going a little longer and then turn right into it slowly.",
    "speed": 2.7
  },
  "53": {
    "t": 13.25,
    "reason": "At the junction the side road branches off to the right, and the way is clear. I start a gentle right turn now and hold about 2.5 m/s.",
    "speed": 2.6
  },
  "54": {
    "t": 13.5,
    "reason": "In the junction with no traffic; continuing the right turn into the side street at a slow, steady speed.",
    "speed": 2.5
  },
  "55": {
    "t": 13.75,
    "reason": "Still in the right turn: the road keeps bending right past the hedge corner and nothing is in the way, so I keep steering right at a slow, steady speed.",
    "speed": 2.6
  },
  "56": {
    "t": 14.0,
    "reason": "The road ahead is clear and splits into two arms; to turn right I keep straight for a few metres, then bend right into the right-hand arm at a gentle speed.",
    "speed": 2.6
  },
  "57": {
    "t": 14.25,
    "reason": "The road ends in a T-junction ahead and continues to the right; nothing is in the way, so I slow to a turning speed and steer into the right arm.",
    "speed": 2.6
  },
  "58": {
    "t": 14.5,
    "reason": "At the T-junction with no traffic in sight, so I start the right turn now, slowly, and stay in the right-hand lane of the cross road.",
    "speed": 2.5
  },
  "59": {
    "t": 14.75,
    "reason": "At the T-junction with the cross street clear, I turn right into the near-side right lane at low speed.",
    "speed": 2.5
  },
  "60": {
    "t": 15.0,
    "reason": "At the T-junction the cross street is clear, so I'm turning right into it at a slow, steady speed and keeping in my lane.",
    "speed": 2.5
  },
  "61": {
    "t": 15.25,
    "reason": "I'm at a T-junction and need to turn right. The street ahead is clear. There is a parked car on the right side further along the new street, so I take a moderate curve at low speed.",
    "speed": 2.5
  },
  "62": {
    "t": 15.5,
    "reason": "At the T-junction with the cross street just ahead, I start the right turn now and stay in the right lane at a slow speed. A car is parked further along on the right.",
    "speed": 2.5
  },
  "63": {
    "t": 15.75,
    "reason": "At the T-junction the road continues to the right with a car parked on its right side, so I keep turning right at a slow speed and stay clear of the parked car.",
    "speed": 2.5
  },
  "64": {
    "t": 16.0,
    "reason": "I'm partway through the right turn, and the new street runs off to the right. I'm keeping the turn going at low speed and staying left of the car parked on the right side of that street.",
    "speed": 2.5
  },
  "65": {
    "t": 16.25,
    "reason": "Still in the right turn into the new street; I keep curving right, staying in the lane and leaving room to the left of the car parked on the right side.",
    "speed": 2.5
  },
  "66": {
    "t": 16.5,
    "reason": "The right turn into the new street is still in progress; I keep curving right along the asphalt, staying left of the car parked on the right side of the street, at a low speed.",
    "speed": 2.5
  },
  "67": {
    "t": 16.75,
    "reason": "Finishing the right turn into the street, which runs off to the right; a car is parked on the right side, so I keep to its left at low speed.",
    "speed": 2.5
  },
  "68": {
    "t": 17.0,
    "reason": "Finishing the right turn into a narrow street with cars parked along its right side, so I keep curving right while staying to the left of the parked red car, at low speed.",
    "speed": 2.5
  },
  "69": {
    "t": 17.25,
    "reason": "Completing the right turn into the street; parked cars line its right side, so stay left of them and keep a slow turning speed.",
    "speed": 2.5
  },
  "70": {
    "t": 17.5,
    "reason": "Finishing the right turn into the residential street. Parked cars line its right side, so I keep left of them at a low speed.",
    "speed": 2.5
  }
};
