# Practice user stories for `ai-qa-practice`

Draft issues for the Sauce Demo app (https://www.saucedemo.com). Each `## ` section below is one GitHub issue: the heading is the title, and the body is everything under it. Labels are listed in the first line of each body.

To post from a session with the `github` MCP server connected, ask:
"Create one issue per story in stories/practice-issues.md in my ai-qa-practice repo, with the listed labels."

---

## Story: Shopper can log in

Labels: `story`, `area:login`

**As a** shopper
**I want to** log in with my username and password
**So that** I can browse and buy products

### Acceptance criteria
1. A valid user who enters correct credentials lands on the Products page (`/inventory.html`).
2. A locked-out user sees an error message containing "locked out" and stays on the login page.
3. Submitting with an empty username shows "Username is required"; an empty password shows "Password is required".
4. A wrong password shows an error saying the username and password do not match.
5. The error message can be dismissed with its X button.

---

## Story: Shopper can add and remove products in the cart

Labels: `story`, `area:checkout`

**As a** shopper
**I want to** add products to my cart and remove them
**So that** I can choose what I buy

### Acceptance criteria
1. Clicking "Add to cart" changes the button to "Remove" and increases the cart badge by 1.
2. Clicking "Remove" (on the Products page or the Cart page) removes the item and decreases the badge.
3. The cart badge is hidden when the cart is empty.
4. The Cart page lists every added product with its correct name and price.
5. The cart keeps its contents when the shopper moves between pages.

---

## Story: Shopper can complete checkout

Labels: `story`, `area:checkout`

**As a** shopper
**I want to** enter my details and confirm my order
**So that** I can buy the products in my cart

### Acceptance criteria
1. Checkout requires First Name, Last Name and Postal Code; each missing field shows its own error.
2. The overview page shows an item total equal to the sum of the product prices, plus tax and a final total.
3. Clicking "Finish" shows "Thank you for your order!" and empties the cart.
4. Clicking "Cancel" on either checkout step goes back to the previous page without losing the cart.

---

## Story: Shopper can sort products

Labels: `story`, `area:inventory`

**As a** shopper
**I want to** sort the product list
**So that** I can find products faster

### Acceptance criteria
1. Default order is Name (A to Z).
2. Sorting by Name (Z to A) reverses the alphabetical order.
3. Sorting by Price (low to high) and Price (high to low) orders products correctly by price.
4. The chosen sort option stays selected after sorting.

---

## Story: Shopper can log out

Labels: `story`, `area:login`

**As a** shopper
**I want to** log out
**So that** nobody else can use my session on a shared device

### Acceptance criteria
1. Choosing "Logout" from the menu returns the shopper to the login page.
2. After logging out, opening `/inventory.html` directly shows an error and does not show products.
3. Pressing the browser Back button after logging out does not show the Products page.
