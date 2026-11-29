using System;
using Boo.Lang.Runtime;

[Serializable]
public class AchievementItem : MonoBehaviourExt
{
	public string key;

	public UILabel headerLabel;

	public UILabel descriptionLabel;

	public UISprite iconSprite;

	public virtual object title
	{
		set
		{
			UILabel uILabel = headerLabel;
			object obj = value;
			if (!(obj is string))
			{
				obj = RuntimeServices.Coerce(obj, typeof(string));
			}
			uILabel.text = (string)obj;
		}
	}

	public virtual object text
	{
		set
		{
			UILabel uILabel = descriptionLabel;
			object obj = value;
			if (!(obj is string))
			{
				obj = RuntimeServices.Coerce(obj, typeof(string));
			}
			uILabel.text = (string)obj;
		}
	}

	public virtual object icon
	{
		set
		{
			UISprite uISprite = iconSprite;
			object obj = value;
			if (!(obj is string))
			{
				obj = RuntimeServices.Coerce(obj, typeof(string));
			}
			uISprite.spriteName = (string)obj;
		}
	}

	public AchievementItem()
	{
		key = string.Empty;
	}
}
