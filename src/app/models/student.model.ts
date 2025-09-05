export interface Subject {
  name: string;
  marks: number;
  outOf: number;
  percentage: number;
}

export interface Student {
  id: number;
  name: string;
  city: string;
  address: string;
  birthDate: string;
  isActive: boolean;
  subjects?: Subject[]; // new field
}
