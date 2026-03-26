#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <ctype.h>

#define MAX_LINES 100
#define MAX_LEN 50

typedef struct {
    char result[MAX_LEN];
    char arg1[MAX_LEN];
    char op[MAX_LEN];
    char arg2[MAX_LEN];
    int isDead;
    int hasOp; 
} TAC;

TAC code[MAX_LINES];
int lineCount = 0;

int isNumber(char *str) {
    for (int i = 0; str[i] != '\0'; i++) {
        if (!isdigit(str[i]) && str[i] != '-') return 0;
    }
    return 1;
}

void constantFolding() {
    for (int i = 0; i < lineCount; i++) {
        if (code[i].isDead || !code[i].hasOp) continue;

        if (isNumber(code[i].arg1) && isNumber(code[i].arg2)) {
            int v1 = atoi(code[i].arg1);
            int v2 = atoi(code[i].arg2);
            int res = 0;

            if (strcmp(code[i].op, "+") == 0) res = v1 + v2;
            else if (strcmp(code[i].op, "-") == 0) res = v1 - v2;
            else if (strcmp(code[i].op, "*") == 0) res = v1 * v2;
            else if (strcmp(code[i].op, "/") == 0) {
                if (v2 != 0) res = v1 / v2; else res = 0; 
            }

            sprintf(code[i].arg1, "%d", res);
            code[i].hasOp = 0; 
            printf("LOG: [Constant Folding] Line %d became %s = %d\n", i+1, code[i].result, res);
        }
    }
}

void deadCodeElimination() {
    for (int i = 0; i < lineCount - 1; i++) { 
        if (code[i].isDead) continue;
        
        char *target = code[i].result;
        int isUsed = 0;

        for (int j = i + 1; j < lineCount; j++) {
            if (!code[j].isDead) {
                if (strcmp(code[j].arg1, target) == 0) isUsed = 1;
                if (code[j].hasOp && strcmp(code[j].arg2, target) == 0) isUsed = 1;
            }
        }

        if (!isUsed) {
            code[i].isDead = 1;
            printf("LOG: [Dead Code] Removed Line %d (%s)\n", i+1, target);
        }
    }
}

int main() {
    char line[100];
    
    // Read input until end of file/stream
    while (fgets(line, sizeof(line), stdin)) {
        line[strcspn(line, "\n")] = 0; 
        if (strlen(line) == 0) continue;

        char r[MAX_LEN], eq[5], a1[MAX_LEN], o[5], a2[MAX_LEN];
        int items = sscanf(line, "%s %s %s %s %s", r, eq, a1, o, a2);
        
        if (items == 5) { // t1 = a + b
            strcpy(code[lineCount].result, r);
            strcpy(code[lineCount].arg1, a1);
            strcpy(code[lineCount].op, o);
            strcpy(code[lineCount].arg2, a2);
            code[lineCount].hasOp = 1;
        } else if (items == 3) { // t1 = 10
            strcpy(code[lineCount].result, r);
            strcpy(code[lineCount].arg1, a1);
            code[lineCount].hasOp = 0;
        }
        code[lineCount].isDead = 0;
        lineCount++;
    }

    constantFolding();
    deadCodeElimination();

    printf("---OUTPUT---\n");
    for (int i = 0; i < lineCount; i++) {
        if (!code[i].isDead) {
            if (code[i].hasOp)
                printf("%s = %s %s %s\n", code[i].result, code[i].arg1, code[i].op, code[i].arg2);
            else
                printf("%s = %s\n", code[i].result, code[i].arg1);
        }
    }

    return 0;
}