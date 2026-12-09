# Medical Image Annotation Tool: quick guide for readers

> The tool records the regions you mark on each image and, when the study asks for it, one of two classes per image. It is for research and does not replace clinical reading or reporting.

## Before you start

- Use Google Chrome at **100 % browser zoom**, and do not change the zoom during a session.
- Use the same computer and monitor for the whole study if you can.
- Each image is shown at its native size. If it does not fit in the window, use the scroll bars of the image area.
- Check that the panel on the left shows the expected image number and saved count.

## Reading one image

| Step | What to do |
|---|---|
| **1. Look** | Look at the whole image before marking anything. |
| **2. Mark** | Choose **Brush** and click or drag over the region. Each grid cell is either marked or not. The size menu sets the brush from **1 cell** to **16 × 16** cells; use the smallest size that lets you follow the region. |
| **3. Correct** | Use **Eraser**, **Undo** or **Redo**. The colour squares change the brush and grid colours for viewing only; the saved mask is the same. |
| **4. Classify** | If the panel shows **REQUIRED STUDY ASSESSMENT**, choose **Class 1** or **Class 0**, as described in your study instructions. |
| **5. Save** | Optionally check the result with **Review output**, then press **Save & next image** (**Save image** on the last one). |

When study rules are on, the tool does not save an image without a class, a Class 1 image with nothing marked, or a Class 0 image with marks. It tells you why, and you can correct and save again.

## Going back and continuing later

- The images come in a random order that is fixed for the session. If you close the tool and start it again, it continues in the same order with your saved work.
- **Previous image** opens an image you have already saved, with its class and marks. If you change it, save again: the new version replaces the old one, and the old one is kept in the background.
- After the last image, the tool tells you that the session is complete.

## What is recorded

Besides your marks and classes, the tool keeps a technical log in `results`: screen and window size, display scaling and zoom, time spent and number of edits per image. It contains no personal information.

**Checklist:** look at the whole image first · use a small brush near edges · choose the class · save before moving on.
