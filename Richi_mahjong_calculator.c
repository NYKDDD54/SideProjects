#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdbool.h>
#include <math.h>
#include <pwd.h>
#include <sys/types.h>
#include <unistd.h>

#define RED   "\x1B[91m"
#define GRN   "\x1B[92m"
#define BLU   "\x1B[94m"
#define CYN   "\x1B[96m"
#define WHT   "\x1B[97m"
#define RESET "\033[0m"

float fu, fu2, fu3;
int i = 0, j = 0, k = 0;
int counters, win, anyTsumo, anyRichi, fan, fan2, fan3;
int rounds = 1, rotation = 1;
int dealer[4], temp[4];
char name[4][20];
int tenpai[4] = {0, 0, 0, 0};
int tsumo[4] = {0, 0, 0, 0};
int ron[4] = {0, 0, 0, 0};
int discard[4] = {0, 0, 0, 0};
int richi[4] = {0, 0, 0, 0};
int tempRichi[4] = {0, 0, 0, 0};
int score[4] = {25000, 25000, 25000, 25000};
int tempScore[4] = {25000, 25000, 25000, 25000};
char *wind[] = {"East","South","West","North"};
char *Chi_wind[] = {"東", "南", "西", "北"};
int *ptrScore = score;
void Tie(int *ptrScore, int richi[]);
void Tsumo(int *ptrScore);
void Ron(int *ptrScore);
void scoreDisplay (int *ptrscore);
float calPoints(int fan, float fu);

int main () {

printf(WHT "Enter East, South, West, North player name : \n\n");
printf("East: ");
scanf(" %s", name[0]);
printf("South: ");
scanf(" %s", name[1]);
printf("West: ");
scanf(" %s", name[2]);
printf("North: ");
scanf(" %s", name[3]);
printf("\n\n= = = = = = = = = = = = = = = = = = =\n");
printf("\n%10s %s\n%10s %s\n%10s %s\n%10s %s\n\n","East: ", name[0],"South: ",  name[1], "West: ", name[2], "North: ", name[3]);
printf("Starting point is: 25000\n\n");
printf("= = = = = = = = = = = = = = = = = = =\n\n");

//Loop for unlimited time
while ( true ) {

printf(WHT "Round %d - %s %d rotation with %d counters (%s%d局%d本場)\n", rounds, wind[i], rotation, counters, Chi_wind[i], rotation, counters);

//Rotation is the same as the direction of the dealer.
switch (rotation) {
    case 1:
    dealer[0] = 1, dealer[1] = 0, dealer[2] = 0, dealer[3] = 0;
    break;
    case 2:
    dealer[0] = 0, dealer[1] = 1, dealer[2] = 0, dealer[3] = 0;
    break;
    case 3:
    dealer[0] = 0, dealer[1] = 0, dealer[2] = 1, dealer[3] = 0;
    break;
    case 4:
    dealer[0] = 0, dealer[1] = 0, dealer[2] = 0, dealer[3] = 1;
    break;
}

printf("\nDoes anyone Richi?(立直) Yes:1 No:0\n");
scanf("%d", &anyRichi);
while (!(anyRichi == 0 || anyRichi == 1)) {
    printf("\nInvalid input.\n");
    printf("\nDoes anyone Richi?(立直) Yes:1 No:0\n");
    scanf("%d", &anyRichi);
}

if (anyRichi == 1) {
    printf("\nWho Richi? %s/%s/%s/%s Yes:1 No:0\n\n", name[0], name[1], name[2], name[3]);
    printf("%s: ", name[0]);
    scanf(" %d", &richi[0]);
    printf("%s: ", name[1]);
    scanf(" %d", &richi[1]);
    printf("%s: ", name[2]);
    scanf(" %d", &richi[2]);
    printf("%s: ", name[3]);
    scanf(" %d", &richi[3]);
}

//The player who Richi has to pay 1000 points first.
for (j = 0;j < 4;j++) {
    score[j] -= richi[j] * 1000;
}

printf("\nDoes anyone win a hand? Yes:1 No:0\n\nIf abortive draws is declared(流局):99\n");
scanf("%d", &win);
while (!(win == 0 || win == 1 || win == 55699 || win == 69 || win == 99)) {
    printf("\nInvalid input.\n");
    printf("\nDoes anyone win a hand? Yes:1 No:0\nIf abortive draws is declared(流局):99\n");
    scanf("%d", &win);
}

//Direction , Rotation and Counters modification if needed.
if (win == 69) {
    printf(BLU "\nEnter Direction , Rotation and Counters modification: \n");
    printf("Direction: East/South/West/North = 0/1/2/3");
    printf("\n\nDirection: ");
    scanf("%d", &i);
    printf("\nRotation: East/South/West/North = 1/2/3/4\n");
    printf("\n\nRotation: ");
    scanf("%d", &rotation);
    printf("\n\nCounters: ");
    scanf("%d", &counters, RESET);
    printf(WHT "Round %d - %s %d rotation with %d counters (%s%d局%d本場)\n", rounds, wind[i], rotation, counters, Chi_wind[i], rotation, counters, RESET);

    printf(WHT "\nDoes anyone win a hand? Yes:1 No:0\n");
    scanf("%d", &win);
    while (!(win == 0 || win == 1 || win == 55699 || win == 69)) {
        printf("\nInvalid input.\n");
        printf("\nDoes anyone win a hand? Yes:1 No:0\n");
        scanf("%d", &win);
    }
}

//Score modification if needed.
if (win == 55699) {
    printf(BLU "\nEnter score modification: %s/%s/%s/%s \n", name[0], name[1], name[2], name[3], RESET);
    scanf("%d%d%d%d", &temp[0], &temp[1], &temp[2], &temp[3]);
    score[0] += temp[0];
    score[1] += temp[1];
    score[2] += temp[2];
    score[3] += temp[3];

    scoreDisplay(score);

    printf(WHT "\nDoes anyone win a hand? Yes:1 No:0\n");
    scanf("%d", &win);
    while (!(win == 0 || win == 1 || win == 55699 || win == 69)) {
        printf("\nInvalid input.\n");
        printf("\nDoes anyone win a hand? Yes:1 No:0\n");
        scanf("%d", &win);
    }
}

if (win == 0) {
    Tie(ptrScore, richi);
}

if (win == 1) {
    printf("\nDoes anyone Tsumo?(自摸) Yes:1 No:0\n");
    scanf("%d", &anyTsumo);
    
    switch (anyTsumo) {
        case 0:
        Ron(ptrScore);
        break;
    
        case 1:
        Tsumo(ptrScore);
        break;
    }
}

//Save for how many times has the player been Richi before anyone Ron.
for (j = 0;j < 4;j++) {
    tempRichi[j] += richi[j];
    richi[j] = 0;
}

//Who Ron will get the point from Richi.
for (j = 0;j < 4;j++) {
    for (k = 0;k < 4;k++) {
        if (ron[j] == true && tempRichi[k] >= 1 || tsumo[j] == true && tempRichi[k] >= 1) {
            score[j] += 1000 * tempRichi[k];
            tempRichi[k] = 0;
        }
    }
}

scoreDisplay(score);

//Calculate the counter whether it shouble be reset or add up.
for (k = 0;k < 4;k++) {
    if (dealer[k] == false && ron[k] == true || dealer[k] == false && tsumo[k] == true) {
        counters = 0;
    }
    if (dealer[k] == true && ron[k] == true || dealer[k] == true && tsumo[k] == true || win == 0) {
        counters++;
        break;
    }
}

int j = 0;

//Calculate whether the dealer should be unchanged or proceeded.
for (k = 0;k < 4;k++) {
    if (win == 99) {
        counters++;
        break;
    }
    //For the last round, if the dealer is Tenpai/Ron/Tsumo, keep playing.
    if (rotation == 4 && i == 3) {
        if (dealer[k] == true && ron[k] == true || dealer[k] == true && tsumo[k] == true || dealer[k] == true && tenpai[k] == true) {
            break;
        }
    }
    //If the dealer is not Tenpai/Ron/Tsumo, change the dealer.
    if (!(dealer[k] == true && tenpai[k] == true || dealer[k] == true && ron[k] == true || dealer[k] == true && tsumo[k] == true)) {
        j++;
        if (j == 4) {
            rotation++;
        }
        if (rotation > 4) {
            rotation = 1;
            i++;
        }
        if (i > 3) {
            i = 0;
        }
    }
}

//Reset all stats.
for (k = 0;k < 4;k++) {
    ron[k] = 0;
    tenpai[k] = 0;
    tsumo[k] = 0;
    discard[k] = 0;
}

//Just to calculate how many games have been passed.Has no effect on the game.
rounds++;

}
return 0;
}

float calPoints(int fan, float fu) {
    float fuNearest10;
    int power = 2 + fan;
    if ( fu == 25) {
        fuNearest10 = fu;   //If fu = 25, it must be seven pairs.
    }
    else {
        fuNearest10 = ceil(fu / 10) * 10;
    }
    int base = fuNearest10 * pow (2, power);
    if (base >= 2000 || fan == 5) {
        return 2000;
    }
    if (fan == 6 || fan == 7) {
        return 3000;
    }
    if (fan == 8 || fan == 9 || fan == 10) {
        return 4000;
    }
    if (fan == 11 || fan == 12) {
        return 6000;
    }
    if (fan >= 13) {
        return 8000;
    }
    else {
    return fuNearest10 * pow (2, power);
    }
}

void Tie(int *ptrScore, int richi[]) {   
    
    int temp = 0;   //Used to store the number of how many players Tenpai.
    int i;
printf(WHT "\nWho Tenpai?(聽牌/叫糊) %s/%s/%s/%s Yes:1 No:0\n\n", name[0], name[1], name[2], name[3]);
printf("%s: ", name[0]);
scanf(" %d", &tenpai[0]);
printf("%s: ", name[1]);
scanf(" %d", &tenpai[1]);
printf("%s: ", name[2]);
scanf(" %d", &tenpai[2]);
printf("%s: ", name[3]);
scanf(" %d", &tenpai[3]);

//If a player declared Richi, then that player must be Tenpai.
for (i = 0;i < 4; i++) {
    if (richi[i] == true) {
        tenpai[i] = 1;
    }
}

for (i = 0; i < 4; i++) {
    while (tenpai[i] != 0 && tenpai[i] != 1) {
        printf("\nInvalid input\n");
        printf("\nWho Tenpai?(聽牌/叫糊) %s/%s/%s/%s Yes:1 No:0\n\n", name[0], name[1], name[2], name[3]);
        printf("%s: ", name[0]);
        scanf(" %d", &tenpai[0]);
        printf("%s: ", name[1]);
        scanf(" %d", &tenpai[1]);
        printf("%s: ", name[2]);
        scanf(" %d", &tenpai[2]);
        printf("%s: ", name[3]);
        scanf(" %d", &tenpai[3]);
    }
}

//To check how many players are Tenpai.
for (i = 0; i < 4; i++) {
    if (tenpai[i] == true) {
            temp += 1;
    }
}

//Refer to the rules, if the player is not Tenpai and other players are Tenpai, the player will lose points and the player who Tenpai will get the points, etc.
for (i = 0;i < 4; i++) {
    if (tenpai[i] == false && temp == 3) {
        score[i] -= 3000;
    }
    else if (tenpai[i] == false && temp == 2) {
        score[i] -= 1500;
    }
    else if (tenpai[i] == false && temp == 1) {
        score[i] -= 1000;
    }
    else if (tenpai[i] == true && temp == 3) {
        score[i] += 1000;
    }
    else if (tenpai[i] == true && temp == 2) {
        score[i] += 1500;
    }
    else if (tenpai[i] == true && temp == 1) {
        score[i] += 3000;
    }
} 
}

void Tsumo(int *ptrScore) {
    
    int i, j;
    printf(WHT "\nWho Tsumo?(自摸) %s/%s/%s/%s Yes:1, No:0 \n\n", name[0], name[1], name[2], name[3]);
    printf("%s: ", name[0]);
    scanf(" %d", &tsumo[0]);
    printf("%s: ", name[1]);
    scanf(" %d", &tsumo[1]);
    printf("%s: ", name[2]);
    scanf(" %d", &tsumo[2]);
    printf("%s: ", name[3]);
    scanf(" %d", &tsumo[3]);
    
    //At most one player can Tsumo at a time and has to be a player Tsumo cause it is inside a Tsumo function.
    for (i = 0;i < 4;i++) {
        while (!(tsumo[0] && !tsumo[1] && !tsumo[2] && !tsumo[3] || !tsumo[0] && tsumo[1] && !tsumo[2] && !tsumo[3] || !tsumo[0] && !tsumo[1] && tsumo[2] && !tsumo[3] || !tsumo[0] && !tsumo[1] && !tsumo[2] && tsumo[3])) {
            printf("\nInvalid input.\n");
            printf("\nWho Tsumo?(自摸) %s/%s/%s/%s Yes:1, No:0 \n\n", name[0], name[1], name[2], name[3]);
            printf("%s: ", name[0]);
            scanf(" %d", &tsumo[0]);
            printf("%s: ", name[1]);
            scanf(" %d", &tsumo[1]);
            printf("%s: ", name[2]);
            scanf(" %d", &tsumo[2]);
            printf("%s: ", name[3]);
            scanf(" %d", &tsumo[3]);
        }
    }
    
    do {
    printf("\nHow many Fan(飜) and Fu(符)? For example: Fan: 3 Fu: 50.\nFor Fu, if Fan >= 5, just enter Fu:0");
    printf("\n\nFan: ");
    scanf("%d", &fan);
    printf("\nFu: ");
    scanf("%f", &fu);
    }
    while (fan <= 0 || fan >= 15 && fu <= 20 || fu >= 110);

    for (i = 0;i < 4;i++) {
        if (tsumo[i] == true && dealer[i] == true) {
            for (j = 0;j < 4;j++) {
                if (tsumo[j] == true && dealer[j] == true) {
                score[j] += ceil(6 * calPoints(fan, fu) / 100)* 100 + 300 * counters;
            }
                if (tsumo[j] == false && dealer[j] == false) {
                score[j] -= ceil(2 * calPoints(fan, fu) / 100)* 100 + 100 * counters;
                }
            }
        }
        else if (tsumo[i] == true && dealer[i] == false) {
            for (j = 0;j < 4;j++) {
                if (tsumo[j] == true && dealer[j] == false) {
                score[j] += ceil(4 * calPoints(fan, fu) / 100)* 100 + 300 * counters;
                }
                if (tsumo[j] == false && dealer[j] == true) {
                score[j] -= ceil(2 * calPoints(fan, fu) / 100)* 100 + 100 * counters;
                }
                if (tsumo[j] == false && dealer[j] == false) {
                score[j] -= ceil(1 * calPoints(fan, fu) / 100)* 100 + 100 * counters;
                }
            }
        }
    }
}

void Ron(int *ptrScore) {
    
    int i = 0, j = 0, winner = 0, save = 0;
    printf(WHT "\nWho Ron?(榮糊) %s/%s/%s/%s Yes:1 No:0\n\n", name[0], name[1], name[2], name[3]);
    printf("%s: ", name[0]);
    scanf(" %d", &ron[0]);
    printf("%s: ", name[1]);
    scanf(" %d", &ron[1]);
    printf("%s: ", name[2]);
    scanf(" %d", &ron[2]);
    printf("%s: ", name[3]);
    scanf(" %d", &ron[3]);
    
    //At most 3 players Ron or at least 1 player Ron.
    while (!((ron[0] || ron[1] || ron[2] || ron[3] == (0 || 1)) || ron[0] && ron[1] && ron[2] && ron[3] || !ron[0] && !ron[1] && !ron[2] && !ron[3])) {
        printf("\nInvalid input.\n");
        printf("\nWho Ron?(榮糊) %s/%s/%s/%s Yes:1 No:0\n\n", name[0], name[1], name[2], name[3]);
        printf("%s: ", name[0]);
        scanf(" %d", &ron[0]);
        printf("%s: ", name[1]);
        scanf(" %d", &ron[1]);
        printf("%s: ", name[2]);
        scanf(" %d", &ron[2]);
        printf("%s: ", name[3]);
        scanf(" %d", &ron[3]);
    }
    
    printf("\nWho Discard it?(出銃) %s/%s/%s/%s Yes:1 No:0\n\n", name[0], name[1], name[2], name[3]);
    printf("%s: ", name[0]);
    scanf(" %d", &discard[0]);
    printf("%s: ", name[1]);
    scanf(" %d", &discard[1]);
    printf("%s: ", name[2]);
    scanf(" %d", &discard[2]);
    printf("%s: ", name[3]);
    scanf(" %d", &discard[3]);

    //Only one player can discard at a time and has to be a player to discard.
    while (!(discard[0] && !discard[1] && !discard[2] && !discard[3] || !discard[0] && discard[1] && !discard[2] && !discard[3] || !discard[0] && !discard[1] && discard[2] && !discard[3] || !discard[0] && !discard[1] && !discard[2] && discard[3])) {
        printf("\nInvalid input.\n");
        printf("\nWho Discard it?(出銃) %s/%s/%s/%s Yes:1 No:0\n\n", name[0], name[1], name[2], name[3]);
        printf("%s: ", name[0]);
        scanf(" %d", &discard[0]);
        printf("%s: ", name[1]);
        scanf(" %d", &discard[1]);
        printf("%s: ", name[2]);
        scanf(" %d", &discard[2]);
        printf("%s: ", name[3]);
        scanf(" %d", &discard[3]);
    }

    for (i = 0;i < 4;i++) {
        if (ron[i] == true) {
            winner++;
        }
    }

    do {
    printf("\nHow many Fan(飜) and Fu(符)? For example: Fan: 3 Fu: 50.\nFor Fu, if Fan >= 5, just enter Fu:0");
    printf("\n\nFan: ");
    scanf("%d", &fan);
    printf("\nFu: ");
    scanf("%f", &fu);
    }
    while (fan <= 0 || fan >= 15 && fu < 20 || fu >= 110);

    do {
    if (winner >= 2) {
        printf("\nHow many Fan(飜) and Fu(符) for second winner? For example: Fan: 3 Fu: 50.\nFor Fu, if Fan >= 5, just enter Fu:0");
        printf("\n\nFan: ");
        scanf("%d", &fan2);
        printf("\nFu: ");
        scanf("%f", &fu2);
        }
    else {
        break;
    }
    }
    while (fan2 <= 0 || fan2 >= 15 && fu2 < 20 || fu2 >= 110);
    
    do {
    if (winner == 3) {
        printf("\nHow many Fan(飜) and Fu(符) for third winner? For example: Fan: 3 Fu: 50.\nFor Fu, if Fan >= 5, just enter Fu:0");
        printf("\n\nFan: ");
        scanf("%d", &fan3);
        printf("\nFu: ");
        scanf("%f", &fu3);
        }
    else {
        break;
    }
    }
    while (fan3 <= 0 || fan3 >= 15 && fu3 < 20 || fu3 >= 110);

    //Save the index of the first winner.
    for (i = 0;i < 4;i++) {
        if (ron[i] == true) {
        save = i;
        break;
        }
    }
    for (i = 0;i < 4;i++) {
        if (dealer[save] == true || dealer[i] == true && discard[i] == true) {
            score[save] += ceil(6 * calPoints(fan, fu) / 100)* 100 + 300 * counters;
            break;
        }
        else if (dealer[save] == false && dealer[i] == false && discard[i] == true) {
            score[save] += ceil(4 * calPoints(fan, fu) / 100)* 100 + 300 * counters;
            break;
        }
    }

    for (i = 0;i < 4;i++) {
        if (discard[i] == true && dealer[save] == true) {
            score[i] -= ceil(6 * calPoints(fan, fu) / 100)* 100 + 300 * counters;
            break;
        }
        if (discard[i] == true && dealer[i] == true) {
            score[i] -= ceil(6 * calPoints(fan, fu) / 100)* 100 + 300 * counters;
            break;
        }
        if (discard[i] == true && dealer[save] == false) {
            score[i] -= ceil(4 * calPoints(fan, fu) / 100)* 100 + 300 * counters;
            break;
        }
    }
    
    //Save the index of the second winner.
    if (winner >= 2) {
        for (i = 0;i < 4;i++) {
            if (ron[i] == true) {
            save = i;
            j++;
                if (j == 2) {
                break;
                }
            }
        }
        for (i = 0;i < 4;i++) {
            if (dealer[save] == true || dealer[i] == true && discard[i] == true) {
                score[save] += ceil(6 * calPoints(fan2, fu2) / 100)* 100 + 300 * counters;
                break;
            }
            else if (dealer[save] == false && dealer[i] == false && discard[i] == true) {
                score[save] += ceil(4 * calPoints(fan2, fu2) / 100)* 100 + 300 * counters;
                break;
            }
        }
        
        for (i = 0;i < 4;i++) {
            if (discard[i] == true && dealer[save] == true) {
                score[i] -= ceil(6 * calPoints(fan2, fu2) / 100)* 100 + 300 * counters;
                break;
            }
            if (discard[i] == true && dealer[i] == true) {
                score[i] -= ceil(6 * calPoints(fan2, fu2) / 100)* 100 + 300 * counters;
                break;
            }
            if (discard[i] == true && dealer[save] == false) {
                score[i] -= ceil(4 * calPoints(fan2, fu2) / 100)* 100 + 300 * counters;
                break;
            }
        }
    }
    
    if (winner == 3) {
        for (i = 0;i < 4;i++) {
            if (ron[i] == true) {
            save = i;
            }
        }
        for (i = 0;i < 4;i++) {
            if (dealer[save] == true || dealer[i] == true && discard[i] == true) {
                score[save] += ceil(6 * calPoints(fan3, fu3) / 100)* 100 + 300 * counters;
                break;
            }
            else if (dealer[save] == false && dealer[i] == false && discard[i] == true) {
                score[save] += ceil(4 * calPoints(fan3, fu3) / 100)* 100 + 300 * counters;
                break;
            }
        }
        
        for (i = 0;i < 4;i++) {
            if (discard[i] == true && dealer[save] == true) {
                score[i] -= ceil(6 * calPoints(fan3, fu3) / 100)* 100 + 300 * counters;
                break;
            }
            if (discard[i] == true && dealer[i] == true) {
                score[i] -= ceil(6 * calPoints(fan3, fu3) / 100)* 100 + 300 * counters;
                break;
            }
            if (discard[i] == true && dealer[save] == false) {
                score[i] -= ceil(4 * calPoints(fan3, fu3) / 100)* 100 + 300 * counters;
                break;
            }
        }
    }
}

void scoreDisplay (int *score) {

    FILE *fptr;

    //Get the username and save the log to a designated location.
    struct passwd *getpwuid(uid_t uid);
    struct passwd *p;
    uid_t  uid=0;
    char *username;
    p = getpwuid(geteuid());
    username = p->pw_name;
    char path[50] = "C:\\Users\\";
    char path2[] = "\\Documents\\MJlog.txt";
    strcat(path, username);
    strcat(path, path2);
    fptr = fopen(path, "a");
    
    if (fptr == NULL) {
        printf("\nError!\n");
        exit(1);
    }
    
    printf(CYN "\n* * * * * * * * * * * * * * * * * * *\n" RESET);
    fprintf(fptr, "  Round %d - %s %d rotation with %d counters (%s%d局%d本場)\n", rounds, wind[i], rotation, counters, Chi_wind[i], rotation, counters);

    fprintf(fptr, "\n%*s", 12,"Ron: ");
    for (j = 0;j < 4;j++) {
        if (ron[j] == true) {
            fprintf(fptr, "%s ", name[j]);
        }
    }
    if (!(ron[0] || ron[1] || ron[2] || ron[3]) == true) {
        fprintf(fptr, "None");
    }
    
    fprintf(fptr, "\n%*s", 12,"Discard: ");
    for (j = 0;j < 4;j++) {
        if (discard[j] == true) {
            fprintf(fptr, "%s ", name[j]);
        }
    }
    if (!(discard[0] || discard[1] || discard[2] || discard[3]) == true) {
        fprintf(fptr, "None");
    }
        
    fprintf(fptr, "\n%*s", 12,"Tsumo: ");
    for (j = 0;j < 4;j++) {
        if (tsumo[j] == true) {
            fprintf(fptr, "%s ", name[j]);
        }
    }
    if (!(tsumo[0] || tsumo[1] || tsumo[2] || tsumo[3]) == true) {
        fprintf(fptr, "None");
    }
        
    fprintf(fptr, "\n%*s", 12,"Tenpai: ");
    for (j = 0;j < 4;j++) {
        if (tenpai[j] == true) {
            fprintf(fptr, "%s ", name[j]);
        }
    }
    if (!(tenpai[0] || tenpai[1] || tenpai[2] || tenpai[3]) == true) {
        fprintf(fptr, "None");
    }
        
    fprintf(fptr, "\n%*s", 12,"Richi: ");
    for (j = 0;j < 4;j++) {
        if (richi[j] == true) {
            fprintf(fptr, "%s ", name[j]);
        }
    }
    if (!(richi[0] || richi[1] || richi[2] || richi[3]) == true) {
        fprintf(fptr, "None");
    }

    fprintf(fptr, "\n\n= = = = = = = = = = = = = = = = = = =\n");
    printf(WHT "\n%*s\n", 24, " Score Table");
    fprintf(fptr, "\n%*s\n", 24, " Score Table");
    
    for (j = 0;j < 4;j++) {
        if (score[j] - tempScore[j] > 0) {
            printf(WHT "\n%*s: %d ",12, name[j], score[j], RESET);
            printf(GRN "(+%d)", score[j] - tempScore[j], RESET);
            fprintf(fptr, "\n%*s: %d ",12, name[j], score[j]);
            fprintf(fptr, "(+%d)", score[j] - tempScore[j]);
        }
        else if (score[j] - tempScore[j] < 0) {
            printf(WHT "\n%*s: %d ",12, name[j], score[j], RESET);
            printf(RED "(%d)", score[j] - tempScore[j], RESET);
            fprintf(fptr, "\n%*s: %d ",12, name[j], score[j]);
            fprintf(fptr, "(%d)", score[j] - tempScore[j]);
        }
        else {
            printf(WHT "\n%*s: %d (+0)",12, name[j], score[j]);
            fprintf(fptr, "\n%*s: %d (+0)",12, name[j], score[j]);
        }
        
        tempScore[j] = score[j];
    }
    
    printf(CYN "\n\n* * * * * * * * * * * * * * * * * * *\n\n" RESET);
    fprintf(fptr, "\n\n* * * * * * * * * * * * * * * * * * *\n\n");
    fclose(fptr);
}