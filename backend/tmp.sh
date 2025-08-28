# 1) Base migration: set proper revision & base down_revision
sed -i -E 's/^revision\s*=.*/revision = "0a139cb7efd8"/' alembic/versions/0a139cb7efd8_add_subject_topic_question_models.py
sed -i -E 's/^down_revision\s*=.*/down_revision = None/' alembic/versions/0a139cb7efd8_add_subject_topic_question_models.py

# 2) FK migration: set its revision and point it to base
sed -i -E 's/^revision\s*=.*/revision = "217ff9b129e9"/' alembic/versions/217ff9b129e9_add_fk_attempt_answers_selected_option_.py
sed -i -E 's/^down_revision\s*=.*/down_revision = "0a139cb7efd8"/' alembic/versions/217ff9b129e9_add_fk_attempt_answers_selected_option_.py

# 3) Switch-to-letter migration: set its own revision to match filename
sed -i -E 's/^revision\s*=.*/revision = "0303225642c4"/' alembic/versions/0303225642c4_switch_attempt_answers_to_letter_choice.py
# its down_revision was already correct (217ff9b129e9); ensure it stays:
sed -i -E 's/^down_revision\s*=.*/down_revision = "217ff9b129e9"/' alembic/versions/0303225642c4_switch_attempt_answers_to_letter_choice.py

