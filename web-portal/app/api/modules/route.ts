import { NextResponse } from 'next/server';
import fs from 'fs';
import path from 'path';

export async function GET() {
    // Go up from web-portal/app/api/modules/route.ts -> web-portal -> root -> scanner/data
    const jsonPath = path.join(process.cwd(), '..', 'scanner', 'data', 'modules.json');

    try {
        if (!fs.existsSync(jsonPath)) {
            return NextResponse.json([]); // Return empty if not yet scanned
        }
        const fileContents = fs.readFileSync(jsonPath, 'utf8');
        const data = JSON.parse(fileContents);
        return NextResponse.json(data);
    } catch (error) {
        console.error("Error reading modules.json:", error);
        return NextResponse.json({ error: "Failed to load data" }, { status: 500 });
    }
}
